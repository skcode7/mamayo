<script lang="ts">
  import { goto } from '$app/navigation';
  import { onMount } from 'svelte';

  import {
    ApiError,
    approveWorkoutSuggestion,
    dismissWorkoutSuggestion,
    fetchDashboardSummary,
    fetchProfile,
    fetchWorkoutSuggestion,
    generateWorkoutSuggestion,
    logoutAuth,
    saveWeeklyGoal,
    syncAll,
    type DashboardSummary,
    type ManualSyncResult,
    type Profile,
    type WorkoutSuggestion
  } from '$lib/api/client';
  import LastActivityCard from '$lib/components/LastActivityCard.svelte';
  import NextWorkoutCard from '$lib/components/NextWorkoutCard.svelte';
  import UserMenu from '$lib/components/UserMenu.svelte';
  import StatCard from '$lib/components/StatCard.svelte';
  import WeeklyGoalCard from '$lib/components/WeeklyGoalCard.svelte';
  import WorkoutSuggestionCard from '$lib/components/WorkoutSuggestionCard.svelte';
  import { hasUnreadChangelog } from '$lib/changelog';
  import { SLEEP_LOW_MINUTES } from '$lib/dashboard';
  import { presentManualSync, presentSyncError } from '$lib/sync';
  import {
    formatDateTime,
    formatDuration,
    formatHeartRate,
    formatPace
  } from '$lib/format';

  const HOME_DAYS = 10;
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

  let suggestion = $state<WorkoutSuggestion | null>(null);
  let suggestionGenerating = $state(false);
  let suggestionDeciding = $state(false);
  let suggestionError = $state<string | null>(null);
  let suggestionConfigRequired = $state(false);
  let suggestionDismissed = $state(false);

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
      summary.training.upcoming.length === 0
  );

  let nextWorkout = $derived(summary?.training.upcoming[0] ?? null);
  let lastActivity = $derived(summary?.activities.recent[0] ?? null);
  let tomorrowIso = $derived.by(() => {
    const date = new Date();
    date.setDate(date.getDate() + 1);
    const local = new Date(
      date.getTime() - date.getTimezoneOffset() * 60000
    );
    return local.toISOString().slice(0, 10);
  });
  let hasSessionTomorrow = $derived(
    summary?.training.upcoming.some((row) => row.date <= tomorrowIso) ?? false
  );
  let showSuggestionCard = $derived(
    summary !== null &&
      !suggestionDismissed &&
      (suggestion?.status === 'pending' ||
        suggestion?.status === 'approved' ||
        !hasSessionTomorrow)
  );
  let sleepAverage = $derived(
    summary?.health.averages.sleep_total_minutes ?? null
  );
  let sleepLow = $derived(
    sleepAverage !== null && sleepAverage < SLEEP_LOW_MINUTES
  );

  async function load() {
    const current = ++requestId;
    loading = true;
    error = null;
    try {
      const data = await fetchDashboardSummary(HOME_DAYS);
      if (current === requestId) {
        summary = data;
        void loadSuggestion();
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

  async function loadSuggestion() {
    try {
      suggestion = await fetchWorkoutSuggestion();
    } catch {
      suggestion = null;
    }
  }

  async function generateSuggestion() {
    if (suggestionGenerating) return;
    suggestionGenerating = true;
    suggestionError = null;
    suggestionConfigRequired = false;
    suggestionDismissed = false;
    try {
      suggestion = await generateWorkoutSuggestion();
      await load();
    } catch (cause) {
      suggestionError =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo generar la sugerencia.';
      suggestionConfigRequired =
        cause instanceof ApiError && cause.status === 503;
    } finally {
      suggestionGenerating = false;
    }
  }

  async function approveSuggestion() {
    if (!suggestion || suggestionDeciding) return;
    suggestionDeciding = true;
    suggestionError = null;
    try {
      suggestion = await approveWorkoutSuggestion(suggestion.id);
      await load();
    } catch (cause) {
      suggestionError =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo aprobar la sugerencia.';
    } finally {
      suggestionDeciding = false;
    }
  }

  async function dismissSuggestion() {
    if (!suggestion || suggestionDeciding) return;
    suggestionDeciding = true;
    suggestionError = null;
    try {
      await dismissWorkoutSuggestion(suggestion.id);
      suggestion = null;
      suggestionDismissed = true;
    } catch (cause) {
      suggestionError =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo descartar la sugerencia.';
    } finally {
      suggestionDeciding = false;
    }
  }

  function openLastActivity() {
    if (!lastActivity) return;
    void goto(`/activities?analysis=${lastActivity.id}`);
  }

  function retry() {
    void load();
  }

  function startSync() {
    syncNotice = null;
  }

  function handleSynced(result: ManualSyncResult) {
    syncNotice = presentManualSync(result);
    void load();
  }

  function handleSyncError(message: string) {
    syncNotice = presentSyncError(message);
  }

  async function runFullSync() {
    if (syncingAll) return;
    startSync();
    if (!navigator.onLine) {
      handleSyncError('Sin conexión. No se puede sincronizar.');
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
          : 'No se pudo completar la sincronización. Intenta de nuevo.'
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
  <title>Mamayo · Inicio</title>
</svelte:head>

<div class="min-h-screen">
  <header class="border-b border-stone-200 bg-white/90 backdrop-blur">
    <div
      class="mx-auto flex max-w-6xl items-start justify-between gap-3 px-4 py-4 sm:items-center"
    >
      <div class="min-w-0">
        <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
          Mamayo
        </p>
        <h1 class="text-2xl font-semibold tracking-tight text-stone-900">
          Inicio
        </h1>
      </div>

      <div class="flex shrink-0 items-center gap-2">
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

  <main class="mx-auto max-w-6xl space-y-6 px-4 py-6 pb-8">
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
      <WeeklyGoalCard goal={summary.weekly_goal} onEdit={openGoalEditor} />

      {#if empty}
        <div
          class="rounded-xl border border-stone-200 bg-white px-4 py-3 text-sm text-stone-600"
        >
          Todavía no hay actividades, salud ni planes para mostrar. Sincroniza COROS
          o carga datos para empezar.
        </div>
      {/if}

      <div class="grid gap-4 sm:grid-cols-2">
        <StatCard
          label="Ritmo promedio"
          value={formatPace(summary.activities.avg_pace_seconds_per_km)}
          hint="Últimos 10 días · FC media {formatHeartRate(summary.activities.avg_hr)}"
        />
        <StatCard
          label="Sueño promedio"
          value={formatDuration(
            sleepAverage === null ? null : sleepAverage * 60
          )}
          hint="Promedio de los últimos 10 días"
          tone={sleepLow ? 'danger' : 'default'}
          badge={sleepLow ? 'Bajo' : ''}
        />
        <NextWorkoutCard workout={nextWorkout} />
        <LastActivityCard activity={lastActivity} onOpen={openLastActivity} />
      </div>

      <a
        href="/training-schedule"
        class="block min-h-20 rounded-2xl border border-orange-200 bg-orange-50/70 px-4 py-4 transition hover:border-orange-300 hover:bg-orange-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600 sm:px-5"
      >
        <span class="min-w-0">
          <span class="block text-xs font-semibold uppercase tracking-wide text-orange-700">
            Entrenamiento
          </span>
          <span class="mt-1 block text-base font-semibold text-stone-900">
            Seguimiento de sesiones
          </span>
          <span class="mt-0.5 block text-sm text-stone-600">
            Compara lo planificado con tus actividades.
          </span>
        </span>
      </a>

      {#if showSuggestionCard}
        <WorkoutSuggestionCard
          {suggestion}
          generating={suggestionGenerating}
          deciding={suggestionDeciding}
          error={suggestionError}
          configRequired={suggestionConfigRequired}
          onGenerate={() => void generateSuggestion()}
          onApprove={() => void approveSuggestion()}
          onDismiss={() => void dismissSuggestion()}
        />
      {/if}
    {/if}
  </main>

  {#if summary}
    <p class="mx-auto max-w-6xl px-4 pb-4 text-right text-xs text-stone-400">
      Actualizado {formatDateTime(summary.generated_at)}
    </p>
  {/if}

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
</div>
