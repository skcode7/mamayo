<script lang="ts">
  import { onMount } from 'svelte';

  import {
    ApiError,
    fetchDashboardSummary,
    type DashboardSummary
  } from '$lib/api/client';
  import ActivityRow from '$lib/components/ActivityRow.svelte';
  import CompetitionRow from '$lib/components/CompetitionRow.svelte';
  import EmptyNote from '$lib/components/EmptyNote.svelte';
  import Section from '$lib/components/Section.svelte';
  import StatCard from '$lib/components/StatCard.svelte';
  import WorkoutRow from '$lib/components/WorkoutRow.svelte';
  import {
    EMPTY,
    formatDate,
    formatDateTime,
    formatDistance,
    formatDuration,
    formatHeartRate,
    formatMetric,
    formatPace,
    formatPercent,
    formatRange
  } from '$lib/format';

  const PERIODS = [7, 28, 90] as const;

  let days = $state(28);
  let summary = $state<DashboardSummary | null>(null);
  let loading = $state(true);
  let error = $state<string | null>(null);
  let online = $state(true);
  let requestId = 0;

  let empty = $derived(
    summary !== null &&
      summary.activities.count === 0 &&
      summary.activities.recent.length === 0 &&
      summary.health.latest === null &&
      summary.training.active_plan === null &&
      summary.training.upcoming.length === 0 &&
      summary.competitions.recent.length === 0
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
      summary = null;
      error =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo conectar con la API. Revisá que esté levantada y que CORS permita este origen.';
    } finally {
      if (current === requestId) {
        loading = false;
      }
    }
  }

  function selectDays(option: number) {
    if (option === days) return;
    days = option;
    void load();
  }

  function retry() {
    void load();
  }

  onMount(() => {
    online = navigator.onLine;
    const handleOnline = () => {
      online = true;
      void load();
    };
    const handleOffline = () => {
      online = false;
    };
    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);

    if (navigator.onLine) {
      void load();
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
        <button
          type="button"
          onclick={retry}
          disabled={loading}
          class="rounded-xl border border-stone-300 bg-white px-3 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {loading ? 'Actualizando…' : 'Actualizar'}
        </button>
      </div>
    </div>
  </header>

  <main class="mx-auto max-w-6xl space-y-6 px-4 py-6">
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

      {#if empty}
        <div
          class="rounded-xl border border-stone-200 bg-white px-4 py-3 text-sm text-stone-600"
        >
          Todavía no hay actividades, salud, planes ni competencias para mostrar.
          Sincronizá COROS o cargá datos para empezar.
        </div>
      {/if}

      <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="Actividades"
          value={String(summary.activities.count)}
          hint="{summary.activities.by_sport.length} deportes"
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

      <Section title="Por deporte" subtitle="Sesiones y distancia del periodo">
        {#if summary.activities.by_sport.length}
          <ul class="divide-y divide-stone-100">
            {#each summary.activities.by_sport as sport (sport.sport_type)}
              <li class="flex items-center justify-between gap-4 py-2">
                <div class="min-w-0">
                  <p class="truncate font-medium text-stone-900">
                    {sport.sport_name}
                  </p>
                  <p class="text-sm text-stone-500">
                    {sport.count}
                    {sport.count === 1 ? 'sesión' : 'sesiones'}
                  </p>
                </div>
                <p class="tabular shrink-0 text-sm text-stone-600">
                  {formatDistance(sport.distance_meters)}
                </p>
              </li>
            {/each}
          </ul>
        {:else}
          <EmptyNote text="Sin actividades en este periodo." />
        {/if}
      </Section>

      <div class="grid gap-6 lg:grid-cols-2">
        <Section
          title="Actividades recientes"
          subtitle="Las últimas cinco, aunque estén fuera del periodo"
        >
          {#if summary.activities.recent.length}
            <ul>
              {#each summary.activities.recent as activity (activity.id)}
                <ActivityRow {activity} />
              {/each}
            </ul>
          {:else}
            <EmptyNote text="Todavía no hay actividades registradas." />
          {/if}
        </Section>

        <Section
          title="Salud"
          subtitle={summary.health.latest
            ? `Último registro: ${formatDate(summary.health.latest.date)}`
            : 'Sin registros de salud en el periodo'}
        >
          {#if summary.health.latest}
            {@const latest = summary.health.latest}
            <dl class="grid grid-cols-2 gap-3 text-sm">
              <div class="rounded-xl bg-stone-50 p-3">
                <dt class="text-stone-500">HRV</dt>
                <dd class="tabular mt-1 font-medium text-stone-900">
                  {formatMetric(latest.hrv_avg_ms, 'ms')}
                </dd>
              </div>
              <div class="rounded-xl bg-stone-50 p-3">
                <dt class="text-stone-500">FC en reposo</dt>
                <dd class="tabular mt-1 font-medium text-stone-900">
                  {formatHeartRate(latest.resting_hr)}
                </dd>
              </div>
              <div class="rounded-xl bg-stone-50 p-3">
                <dt class="text-stone-500">Sueño</dt>
                <dd class="tabular mt-1 font-medium text-stone-900">
                  {formatDuration(latest.sleep_total_minutes == null
                    ? null
                    : latest.sleep_total_minutes * 60)}
                </dd>
              </div>
              <div class="rounded-xl bg-stone-50 p-3">
                <dt class="text-stone-500">Recuperación</dt>
                <dd class="tabular mt-1 font-medium text-stone-900">
                  {formatPercent(latest.recovery_pct)}
                </dd>
              </div>
              <div class="rounded-xl bg-stone-50 p-3">
                <dt class="text-stone-500">Estrés</dt>
                <dd class="tabular mt-1 font-medium text-stone-900">
                  {latest.stress_avg ?? EMPTY}
                </dd>
              </div>
              <div class="rounded-xl bg-stone-50 p-3">
                <dt class="text-stone-500">Score de sueño</dt>
                <dd class="tabular mt-1 font-medium text-stone-900">
                  {latest.sleep_score ?? EMPTY}
                </dd>
              </div>
            </dl>
            <div class="mt-4 rounded-xl border border-stone-100 p-3">
              <p class="text-xs font-medium uppercase tracking-wide text-stone-500">
                Promedios del periodo
              </p>
              <dl class="mt-2 grid grid-cols-2 gap-2 text-sm text-stone-600">
                <div class="flex justify-between gap-2">
                  <dt>HRV</dt>
                  <dd class="tabular">
                    {formatMetric(summary.health.averages.hrv_avg_ms, 'ms')}
                  </dd>
                </div>
                <div class="flex justify-between gap-2">
                  <dt>FC reposo</dt>
                  <dd class="tabular">
                    {formatHeartRate(summary.health.averages.resting_hr)}
                  </dd>
                </div>
                <div class="flex justify-between gap-2">
                  <dt>Sueño</dt>
                  <dd class="tabular">
                    {formatDuration(summary.health.averages.sleep_total_minutes ==
                    null
                      ? null
                      : summary.health.averages.sleep_total_minutes * 60)}
                  </dd>
                </div>
                <div class="flex justify-between gap-2">
                  <dt>Recuperación</dt>
                  <dd class="tabular">
                    {formatPercent(summary.health.averages.recovery_pct)}
                  </dd>
                </div>
              </dl>
            </div>
          {:else}
            <EmptyNote text="No hay salud registrada en este periodo." />
          {/if}
        </Section>
      </div>

      <div class="grid gap-6 lg:grid-cols-2">
        <Section
          title="Plan y próximas sesiones"
          subtitle={summary.training.active_plan
            ? `${summary.training.active_plan.name} · ${summary.training.active_plan.status ?? ''}`
            : 'Sin plan en progreso'}
        >
          {#if summary.training.active_plan}
            {@const plan = summary.training.active_plan}
            <div class="mb-3 rounded-xl bg-stone-50 p-3 text-sm">
              <p class="font-medium text-stone-900">{plan.name}</p>
              <p class="mt-1 text-stone-500">
                {formatDate(plan.start_date)} – {formatDate(plan.end_date)}
                · {plan.weeks ?? EMPTY} semanas
              </p>
            </div>
          {/if}

          {#if summary.training.upcoming.length}
            <ul>
              {#each summary.training.upcoming as workout (workout.id)}
                <WorkoutRow {workout} />
              {/each}
            </ul>
          {:else}
            <EmptyNote text="No hay sesiones agendadas desde hoy." />
          {/if}
        </Section>

        <Section
          title="Competencias recientes"
          subtitle="Las últimas tres, aunque estén fuera del periodo"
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
    Mamayo · datos de tu cuenta
  </footer>
</div>
