<script lang="ts">
  import { goto } from '$app/navigation';
  import { onMount } from 'svelte';

  import {
    ApiError,
    fetchDashboardSummary,
    fetchProfile,
    logoutAuth,
    saveWeeklyGoal,
    syncAll,
    type DashboardSummary,
    type ManualSyncResult,
    type Profile
  } from '$lib/api/client';
  import ActivityRow from '$lib/components/ActivityRow.svelte';
  import CompetitionRow from '$lib/components/CompetitionRow.svelte';
  import EmptyNote from '$lib/components/EmptyNote.svelte';
  import FloatingActions from '$lib/components/FloatingActions.svelte';
  import NextWorkoutCard from '$lib/components/NextWorkoutCard.svelte';
  import UserMenu from '$lib/components/UserMenu.svelte';
  import Section from '$lib/components/Section.svelte';
  import StatCard from '$lib/components/StatCard.svelte';
  import WeeklyGoalCard from '$lib/components/WeeklyGoalCard.svelte';
  import { hasUnreadChangelog } from '$lib/changelog';
  import {
    HRV_LOW_MS,
    SLEEP_LOW_MINUTES,
    runningDistance
  } from '$lib/dashboard';
  import {
    formatDateTime,
    formatDistance,
    formatDuration,
    formatHeartRate,
    formatMetric,
    formatPace,
    formatRange
  } from '$lib/format';

  const PERIODS = [7, 28, 90] as const;

  let days = $state(7);
  let summary = $state<DashboardSummary | null>(null);
  let loading = $state(true);
  let error = $state<string | null>(null);
  let syncNotice = $state<{
    tone: 'success' | 'warning' | 'error';
    text: string;
  } | null>(null);
  let syncingAll = $state(false);
  let loggingOut = $state(false);
  let profile = $state<Profile | null>(null);
  let online = $state(true);
  let changelogUnread = $state(false);
  let requestId = 0;

  let goalDialog = $state<HTMLDialogElement | null>(null);
  let goalKm = $state('');
  let goalError = $state<string | null>(null);
  let savingGoal = $state(false);

  let empty = $derived(
    summary !== null &&
      summary.activities.count === 0 &&
      summary.activities.recent.length === 0 &&
      summary.health.latest === null &&
      summary.training.active_plan === null &&
      summary.training.upcoming.length === 0 &&
      summary.competitions.recent.length === 0
  );

  let nextWorkout = $derived(summary?.training.upcoming[0] ?? null);
  let sleepAverage = $derived(
    summary?.health.averages.sleep_total_minutes ?? null
  );
  let hrvAverage = $derived(summary?.health.averages.hrv_avg_ms ?? null);
  let sleepLow = $derived(
    sleepAverage !== null && sleepAverage < SLEEP_LOW_MINUTES
  );
  let hrvLow = $derived(hrvAverage !== null && hrvAverage < HRV_LOW_MS);
  let runningMeters = $derived(
    summary ? runningDistance(summary.activities.by_sport) : 0
  );

  async function load() {
    const current = ++requestId;
    loading = true;
    error = null;
    try {
      const data = await fetchDashboardSummary(days);
      if (current === requestId) {
        summary = data;
      }
    } catch (cause) {
      if (current !== requestId) return;
      if (cause instanceof ApiError && cause.status === 401) {
        return;
      }
      summary = null;
      error =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo conectar con la API. Revisa que esté levantada y que CORS permita este origen.';
    } finally {
      if (current === requestId) {
        loading = false;
      }
    }
  }

  async function loadProfile() {
    try {
      profile = await fetchProfile();
    } catch {
      profile = null;
    }
  }

  function selectDays(option: number) {
    days = option;
    void load();
  }

  function retry() {
    void load();
  }

  function startSync() {
    syncNotice = null;
  }

  function formatSyncResult(result: ManualSyncResult): string {
    const labels: Record<string, string> = {
      activities: 'Actividades',
      health: 'Salud',
      plans: 'Planes'
    };
    const parts = Object.entries(result.scopes).map(([name, scope]) => {
      const label = labels[name] ?? name;
      if (scope.status === 'failed') {
        return `${label}: ${scope.error ?? 'falló'}`;
      }
      const run = scope.run;
      if (!run) return `${label}: ${scope.status}`;
      if (name === 'activities') {
        return `${label}: ${run.created} nuevas, ${run.updated} actualizadas`;
      }
      return `${label}: ${run.found}`;
    });
    return parts.join(' · ');
  }

  function handleSynced(result: ManualSyncResult) {
    syncNotice = {
      tone: result.status === 'completed' ? 'success' : 'warning',
      text:
        result.status === 'completed'
          ? `Sincronización completa. ${formatSyncResult(result)}`
          : `Sincronización parcial. ${formatSyncResult(result)}`
    };
    void load();
  }

  function handleSyncError(message: string) {
    syncNotice = { tone: 'error', text: message };
  }

  async function runFullSync() {
    if (syncingAll) return;
    startSync();
    if (!navigator.onLine) {
      handleSyncError('Sin conexión. No se puede sincronizar con COROS.');
      return;
    }
    syncingAll = true;
    try {
      const result = await syncAll();
      handleSynced(result);
    } catch (cause) {
      handleSyncError(
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo sincronizar con COROS. Intenta de nuevo.'
      );
    } finally {
      syncingAll = false;
    }
  }

  async function logout() {
    if (loggingOut) return;
    loggingOut = true;
    try {
      await logoutAuth();
      await goto('/login', { replaceState: true });
    } catch (cause) {
      syncNotice = {
        tone: 'error',
        text:
          cause instanceof ApiError
            ? cause.message
            : 'No se pudo cerrar la sesión.'
      };
    } finally {
      loggingOut = false;
    }
  }

  function openGoalEditor() {
    const target = summary?.weekly_goal.target_distance_meters ?? null;
    goalKm = target === null ? '' : String(target / 1000);
    goalError = null;
    goalDialog?.showModal();
  }

  function closeGoalEditor() {
    goalDialog?.close();
  }

  async function saveGoal() {
    const parsed = Number(goalKm.replace(',', '.'));
    if (!Number.isFinite(parsed) || parsed <= 0) {
      goalError = 'Ingresa un objetivo mayor que cero.';
      return;
    }

    savingGoal = true;
    goalError = null;
    try {
      const updated = await saveWeeklyGoal(Math.round(parsed * 1000));
      if (summary) {
        summary = { ...summary, weekly_goal: updated };
      }
      goalDialog?.close();
    } catch (cause) {
      goalError =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo guardar el objetivo. Intenta de nuevo.';
    } finally {
      savingGoal = false;
    }
  }

  onMount(() => {
    online = navigator.onLine;
    changelogUnread = hasUnreadChangelog();
    const handleOnline = () => {
      online = true;
      void load();
      void loadProfile();
    };
    const handleOffline = () => {
      online = false;
    };
    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);

    if (navigator.onLine) {
      void load();
      void loadProfile();
    } else {
      loading = false;
    }

    return () => {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
    };
  });
</script>

<svelte:head>
  <title>Mamayo · Dashboard</title>
</svelte:head>

<div class="min-h-screen">
  <header class="border-b border-stone-200 bg-white/90 backdrop-blur">
    <div
      class="mx-auto flex max-w-6xl flex-col gap-4 px-4 py-4 sm:flex-row sm:items-center sm:justify-between"
    >
      <div>
        <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
          Mamayo
        </p>
        <h1 class="text-2xl font-semibold tracking-tight text-stone-900">
          Dashboard
        </h1>
      </div>

      <div class="flex flex-wrap items-center gap-2">
        <div
          role="group"
          aria-label="Periodo del resumen"
          class="flex rounded-xl border border-stone-200 bg-stone-50 p-1"
        >
          {#each PERIODS as option}
            <button
              type="button"
              aria-pressed={days === option}
              aria-label={days === option
                ? `Recargar el periodo de ${option} días`
                : `Ver el periodo de ${option} días`}
              title={days === option
                ? `Recargar el periodo de ${option} días`
                : `Ver el periodo de ${option} días`}
              onclick={() => selectDays(option)}
              class="rounded-lg px-3 py-1.5 text-sm font-medium transition {days ===
              option
                ? 'bg-white text-stone-900 shadow-sm'
                : 'text-stone-600 hover:text-stone-900'}"
            >
              {option} días
            </button>
          {/each}
        </div>
        <UserMenu
          nickname={profile?.nickname}
          email={profile?.email}
          syncing={syncingAll}
          loggingOut={loggingOut}
          hasUnreadChangelog={changelogUnread}
          onSync={() => void runFullSync()}
          onLogout={() => void logout()}
        />
      </div>
    </div>
  </header>

  <main class="mx-auto max-w-6xl space-y-6 px-4 py-6 pb-28">
    {#if syncNotice}
      <div
        class="flex items-start justify-between gap-3 rounded-xl border px-4 py-3 text-sm {syncNotice.tone ===
        'error'
          ? 'border-red-200 bg-red-50 text-red-900'
          : syncNotice.tone === 'warning'
            ? 'border-amber-200 bg-amber-50 text-amber-900'
            : 'border-emerald-200 bg-emerald-50 text-emerald-900'}"
      >
        <p
          role={syncNotice.tone === 'error' ? 'alert' : 'status'}
          aria-live="polite"
        >
          {syncNotice.text}
        </p>
        <button
          type="button"
          onclick={() => (syncNotice = null)}
          class="shrink-0 rounded-lg border border-stone-300 bg-white px-3 py-1.5 font-medium"
        >
          Cerrar
        </button>
      </div>
    {/if}

    {#if !online}
      <div
        role="status"
        class="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900"
      >
        Sin conexión. El shell sigue disponible, pero el resumen necesita red.
      </div>
    {/if}

    {#if error}
      <div
        role="alert"
        class="flex flex-col gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-900 sm:flex-row sm:items-center sm:justify-between"
      >
        <p>{error}</p>
        <button
          type="button"
          onclick={retry}
          class="shrink-0 rounded-lg border border-red-300 bg-white px-3 py-1.5 font-medium text-red-800 transition hover:bg-red-100"
        >
          Reintentar
        </button>
      </div>
    {/if}

    {#if loading}
      <div class="space-y-6" aria-hidden="true">
        <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {#each [1, 2, 3, 4] as block (block)}
            <div
              class="h-28 animate-pulse rounded-2xl border border-stone-200 bg-white"
            ></div>
          {/each}
        </div>
        <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {#each [5, 6, 7, 8] as block (block)}
            <div
              class="h-28 animate-pulse rounded-2xl border border-stone-200 bg-white"
            ></div>
          {/each}
        </div>
        <div
          class="h-64 animate-pulse rounded-2xl border border-stone-200 bg-white"
        ></div>
      </div>
    {:else if summary}
      <div
        class="flex flex-col gap-1 sm:flex-row sm:items-end sm:justify-between"
      >
        <div>
          <h2 class="text-lg font-semibold text-stone-900">Periodo</h2>
          <p class="text-sm text-stone-500">
            {formatRange(summary.period.from, summary.period.to)}
          </p>
        </div>
        <p class="text-xs text-stone-400">
          Actualizado {formatDateTime(summary.generated_at)}
        </p>
      </div>

      <WeeklyGoalCard goal={summary.weekly_goal} onEdit={openGoalEditor} />

      {#if empty}
        <div
          class="rounded-xl border border-stone-200 bg-white px-4 py-3 text-sm text-stone-600"
        >
          Todavía no hay actividades, salud, planes ni competencias para mostrar.
          Sincroniza COROS o carga datos para empezar.
        </div>
      {/if}

      <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="Actividades"
          value={String(summary.activities.count)}
          hint="En el periodo"
        />
        <StatCard
          label="Distancia"
          value={formatDistance(summary.activities.distance_meters)}
          hint="En el periodo"
        />
        <StatCard
          label="Duración"
          value={formatDuration(summary.activities.duration_seconds)}
          hint="Tiempo total"
        />
        <StatCard
          label="Ritmo promedio"
          value={formatPace(summary.activities.avg_pace_seconds_per_km)}
          hint="FC media {formatHeartRate(summary.activities.avg_hr)}"
        />
      </div>

      <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <NextWorkoutCard workout={nextWorkout} />
        <StatCard
          label="Sueño promedio"
          value={formatDuration(
            sleepAverage === null ? null : sleepAverage * 60
          )}
          hint="Promedio del periodo"
          tone={sleepLow ? 'danger' : 'default'}
          badge={sleepLow ? 'Bajo' : ''}
        />
        <StatCard
          label="VFC/HRV promedio"
          value={formatMetric(hrvAverage, 'ms')}
          hint="Promedio del periodo"
          tone={hrvLow ? 'danger' : 'default'}
          badge={hrvLow ? 'Bajo' : ''}
        />
        <StatCard
          label="Running"
          value={formatDistance(runningMeters)}
          hint="Distancia del periodo"
        />
      </div>

      <div class="grid gap-6 lg:grid-cols-2">
        <Section
          title="Actividades recientes"
          actionLabel="Ver todas"
          actionHref="/activities"
        >
          {#if summary.activities.recent.length}
            <ul>
              {#each summary.activities.recent.slice(0, 3) as activity (activity.id)}
                <ActivityRow {activity} />
              {/each}
            </ul>
          {:else}
            <EmptyNote text="Todavía no hay actividades registradas." />
          {/if}
        </Section>

        <Section
          title="Competencias recientes"
          actionLabel="Ver todas"
          actionHref="/competitions"
        >
          {#if summary.competitions.recent.length}
            <ul>
              {#each summary.competitions.recent as competition (competition.id)}
                <CompetitionRow {competition} />
              {/each}
            </ul>
          {:else}
            <EmptyNote text="Todavía no hay competencias registradas." />
          {/if}
        </Section>
      </div>
    {/if}
  </main>

  <footer class="border-t border-stone-200 py-6 text-center text-xs text-stone-400">
    Mamayo · datos de tu cuenta ·
    <a
      href="https://www.flaticon.es/uicons"
      target="_blank"
      rel="noopener noreferrer"
      class="underline decoration-stone-300 underline-offset-2 hover:text-stone-600"
    >
      Iconos: Flaticon UIcons
    </a>
  </footer>

  <dialog
    bind:this={goalDialog}
    class="m-auto w-[min(92vw,28rem)] rounded-2xl border border-stone-200 bg-white p-0 shadow-xl backdrop:bg-stone-900/40"
    aria-labelledby="goal-title"
    aria-describedby="goal-help"
  >
    <form
      class="p-5"
      onsubmit={(event) => {
        event.preventDefault();
        void saveGoal();
      }}
    >
      <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
        Objetivo semanal
      </p>
      <h2 id="goal-title" class="mt-1 text-lg font-semibold text-stone-900">
        Kilómetros de running
      </h2>
      <p id="goal-help" class="mt-2 text-sm text-stone-600">
        Se aplica de lunes a domingo. Puedes cambiarlo cuando quieras.
      </p>

      <label for="goal-km" class="mt-4 block text-sm font-medium text-stone-700">
        Objetivo semanal (km)
      </label>
      <input
        id="goal-km"
        type="text"
        inputmode="decimal"
        bind:value={goalKm}
        class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        placeholder="40"
      />

      {#if goalError}
        <p role="alert" class="mt-2 text-sm text-red-700">{goalError}</p>
      {/if}

      <div class="mt-5 flex justify-end gap-2">
        <button
          type="button"
          onclick={closeGoalEditor}
          class="rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50"
        >
          Cancelar
        </button>
        <button
          type="submit"
          disabled={savingGoal}
          class="rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {savingGoal ? 'Guardando…' : 'Guardar'}
        </button>
      </div>
    </form>
  </dialog>

  <FloatingActions />
</div>
