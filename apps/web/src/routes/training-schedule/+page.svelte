<script lang="ts">
  import { onMount } from 'svelte';

  import {
    ApiError,
    fetchActivities,
    fetchTrainingSchedule,
    linkScheduledWorkoutActivity,
    unlinkScheduledWorkoutActivity,
    type Activity,
    type ScheduledWorkout
  } from '$lib/api/client';
  import {
    formatDate,
    formatDateTime,
    formatDistance,
    formatDuration,
    formatHeartRate,
    formatPace
  } from '$lib/format';

  const SCHEDULE_PAGE_SIZE = 100;
  const ACTIVITY_PAGE_SIZE = 100;
  const ACTIVITY_TYPES_BY_PLAN: Record<number, number[]> = {
    1: [100, 102, 103, 104, 105],
    2: [200, 201, 202, 203, 204, 205, 206, 207, 208, 209],
    4: [4, 402],
    5: [101],
    400: [400]
  };

  type ActivityChoice = Pick<
    Activity,
    | 'id'
    | 'sport_type'
    | 'sport_name'
    | 'started_at'
    | 'duration_seconds'
    | 'distance_meters'
  >;

  function localIsoDate(value: Date): string {
    const year = value.getFullYear();
    const month = String(value.getMonth() + 1).padStart(2, '0');
    const day = String(value.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
  }

  function shiftedDate(days: number): string {
    const value = new Date();
    value.setDate(value.getDate() + days);
    return localIsoDate(value);
  }

  let items = $state<ScheduledWorkout[]>([]);
  let total = $state(0);
  let offset = $state(0);
  let loading = $state(true);
  let loadingMore = $state(false);
  let error = $state<string | null>(null);
  let moreError = $state<string | null>(null);
  let scheduleInFlight = $state(false);

  let activityItems = $state<Activity[]>([]);
  let activityTotal = $state(0);
  let activityOffset = $state(0);
  let activitiesLoading = $state(true);
  let activitiesLoadingMore = $state(false);
  let activitiesError = $state<string | null>(null);
  let activitiesMoreError = $state<string | null>(null);
  let activitiesInFlight = false;

  let selectedByWorkout = $state<Record<number, string>>({});
  let actionErrors = $state<Record<number, string>>({});
  let actionNotices = $state<Record<number, string>>({});
  let busyWorkoutId = $state<number | null>(null);
  let rangeError = $state<string | null>(null);
  let fromDate = $state(shiftedDate(-14));
  let toDate = $state(shiftedDate(30));
  let online = $state(true);
  let hasMore = $derived(offset < total);
  let hasMoreActivities = $derived(activityOffset < activityTotal);

  async function loadSchedule(reset = false) {
    if (scheduleInFlight || (!reset && !hasMore)) return;
    scheduleInFlight = true;
    const requestFrom = fromDate;
    const requestTo = toDate;
    if (reset) {
      loading = true;
      error = null;
      moreError = null;
      items = [];
      offset = 0;
      total = 0;
    } else {
      loadingMore = true;
      moreError = null;
    }

    try {
      const page = await fetchTrainingSchedule(
        requestFrom,
        requestTo,
        SCHEDULE_PAGE_SIZE,
        reset ? 0 : offset
      );
      const seen = new Set(items.map((item) => item.id));
      const incoming = reset
        ? page.items
        : page.items.filter((item) => !seen.has(item.id));
      items = reset ? incoming : [...items, ...incoming];
      total = page.total;
      offset = page.offset + page.items.length;
    } catch (cause) {
      const message =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudieron cargar las sesiones planificadas.';
      if (reset) error = message;
      else moreError = message;
    } finally {
      scheduleInFlight = false;
      if (reset) loading = false;
      else loadingMore = false;
    }
  }

  async function loadActivityPage(reset = false) {
    if (activitiesInFlight || (!reset && !hasMoreActivities)) return;
    activitiesInFlight = true;
    if (reset) {
      activitiesLoading = true;
      activitiesError = null;
      activitiesMoreError = null;
      activityItems = [];
      activityOffset = 0;
      activityTotal = 0;
    } else {
      activitiesLoadingMore = true;
      activitiesMoreError = null;
    }

    try {
      const page = await fetchActivities(
        ACTIVITY_PAGE_SIZE,
        reset ? 0 : activityOffset
      );
      const seen = new Set(activityItems.map((item) => item.id));
      const incoming = reset
        ? page.items
        : page.items.filter((item) => !seen.has(item.id));
      activityItems = reset ? incoming : [...activityItems, ...incoming];
      activityTotal = page.total;
      activityOffset = page.offset + page.items.length;
    } catch (cause) {
      const message =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo cargar el historial de actividades.';
      if (reset) activitiesError = message;
      else activitiesMoreError = message;
    } finally {
      activitiesInFlight = false;
      if (reset) activitiesLoading = false;
      else activitiesLoadingMore = false;
    }
  }

  async function refreshLoadedSchedule() {
    const wantedCount = Math.max(offset, SCHEDULE_PAGE_SIZE);
    let nextOffset = 0;
    let refreshed: ScheduledWorkout[] = [];
    let refreshedTotal = total;

    while (nextOffset < wantedCount && nextOffset < refreshedTotal) {
      const page = await fetchTrainingSchedule(
        fromDate,
        toDate,
        SCHEDULE_PAGE_SIZE,
        nextOffset
      );
      refreshed = [...refreshed, ...page.items];
      refreshedTotal = page.total;
      const next = page.offset + page.items.length;
      if (next <= nextOffset || page.items.length === 0) break;
      nextOffset = next;
    }

    items = refreshed;
    total = refreshedTotal;
    offset = refreshed.length;
  }

  async function applyRange() {
    rangeError = null;
    if (!fromDate || !toDate || fromDate > toDate) {
      rangeError = 'Revisa las fechas: el inicio debe ser anterior o igual al final.';
      return;
    }
    selectedByWorkout = {};
    void loadSchedule(true);
  }

  function selectedActivityId(workout: ScheduledWorkout): string {
    return (
      selectedByWorkout[workout.id] ??
      (workout.comparison.activity?.id.toString() ?? '')
    );
  }

  function compatibleActivities(workout: ScheduledWorkout): ActivityChoice[] {
    const sportType = workout.sport_type;
    if (sportType == null) return [];
    const supportedTypes = ACTIVITY_TYPES_BY_PLAN[sportType] ?? [sportType];
    const matches = activityItems
      .filter((activity) => supportedTypes.includes(activity.sport_type))
      .map((activity) => activity as ActivityChoice);
    const linked = workout.comparison.activity;
    if (linked && !matches.some((activity) => activity.id === linked.id)) {
      matches.unshift(linked);
    }
    return matches;
  }

  function sportLabel(sportType: number | null): string {
    if (sportType === 1) return 'Running';
    if (sportType === 2) return 'Ciclismo';
    if (sportType === 4) return 'Fuerza';
    if (sportType === 5) return 'Trail';
    if (sportType === 400) return 'Gym cardio';
    return sportType == null ? 'Deporte sin identificar' : `Deporte ${sportType}`;
  }

  function activityOptionLabel(activity: ActivityChoice): string {
    const date = formatDateTime(activity.started_at);
    const distance = formatDistance(activity.distance_meters);
    const duration = formatDuration(activity.duration_seconds);
    return `${date} · ${activity.sport_name} · ${distance} · ${duration}`;
  }

  function signedDuration(value: number): string {
    if (value === 0) return 'Igual';
    return `${value > 0 ? '+' : '−'}${formatDuration(Math.abs(value))}`;
  }

  function signedDistance(value: number): string {
    if (value === 0) return 'Igual';
    return `${value > 0 ? '+' : '−'}${formatDistance(Math.abs(value))}`;
  }

  function targetLabel(workout: ScheduledWorkout, phaseIndex: number): string {
    const phase = workout.comparison.phases[phaseIndex];
    const label = phase?.target?.label;
    const intensity = phase?.target?.intensity;
    return [
      typeof label === 'string' ? label : '',
      typeof intensity === 'string' ? intensity : ''
    ]
      .filter(Boolean)
      .join(' · ') || 'Sin objetivo detallado';
  }

  function phaseMeasurement(phase: ScheduledWorkout['comparison']['phases'][number]): string {
    const measured = phase.measured;
    if (!measured) return 'Sin medida compatible';
    const values: string[] = [];
    if (typeof measured.distance_meters === 'number') {
      values.push(formatDistance(measured.distance_meters));
    }
    if (typeof measured.duration_seconds === 'number') {
      values.push(formatDuration(measured.duration_seconds));
    }
    if (typeof measured.pace_seconds_per_km === 'number') {
      values.push(formatPace(measured.pace_seconds_per_km));
    }
    if (typeof measured.speed_kmh === 'number') {
      values.push(`${measured.speed_kmh.toLocaleString('es-EC')} km/h`);
    }
    if (typeof measured.avg_hr === 'number') {
      values.push(formatHeartRate(measured.avg_hr));
    }
    return values.join(' · ') || 'Sin medida compatible';
  }

  function associationLabel(workout: ScheduledWorkout): string {
    const source = workout.comparison.association_source;
    if (source === 'manual') return 'Vínculo manual';
    if (source === 'automatic') return 'Coincidencia automática';
    if (source === 'ignored') return 'Pendiente · asociación manual';
    return 'Pendiente de asociación';
  }

  async function linkActivity(workout: ScheduledWorkout) {
    const activityId = Number(selectedActivityId(workout));
    if (!Number.isInteger(activityId) || activityId <= 0) {
      actionErrors = {
        ...actionErrors,
        [workout.id]: 'Elige una actividad del historial.'
      };
      return;
    }
    busyWorkoutId = workout.id;
    actionErrors = { ...actionErrors, [workout.id]: '' };
    actionNotices = { ...actionNotices, [workout.id]: '' };
    try {
      const linked = await linkScheduledWorkoutActivity(workout.id, activityId);
      items = items.map((item) => (item.id === linked.id ? linked : item));
      selectedByWorkout = {
        ...selectedByWorkout,
        [workout.id]: String(activityId)
      };
      actionNotices = {
        ...actionNotices,
        [workout.id]: 'Actividad vinculada. La comparación ya está actualizada.'
      };
      try {
        await refreshLoadedSchedule();
      } catch {
        actionNotices = {
          ...actionNotices,
          [workout.id]:
            'El vínculo se guardó, pero no se pudo actualizar el resto del calendario.'
        };
      }
    } catch (cause) {
      actionErrors = {
        ...actionErrors,
        [workout.id]:
          cause instanceof ApiError
            ? cause.message
            : 'No se pudo vincular la actividad. Intenta de nuevo.'
      };
    } finally {
      busyWorkoutId = null;
    }
  }

  async function unlinkActivity(workout: ScheduledWorkout) {
    if (!window.confirm('¿Quitar solo el vínculo con esta actividad?')) return;
    busyWorkoutId = workout.id;
    actionErrors = { ...actionErrors, [workout.id]: '' };
    actionNotices = { ...actionNotices, [workout.id]: '' };
    try {
      const unlinked = await unlinkScheduledWorkoutActivity(workout.id);
      items = items.map((item) => (item.id === unlinked.id ? unlinked : item));
      selectedByWorkout = { ...selectedByWorkout, [workout.id]: '' };
      actionNotices = {
        ...actionNotices,
        [workout.id]:
          'Vínculo quitado. La sesión y la actividad se conservaron.'
      };
      try {
        await refreshLoadedSchedule();
      } catch {
        actionNotices = {
          ...actionNotices,
          [workout.id]:
            'El vínculo se quitó, pero no se pudo actualizar el resto del calendario.'
        };
      }
    } catch (cause) {
      actionErrors = {
        ...actionErrors,
        [workout.id]:
          cause instanceof ApiError
            ? cause.message
            : 'No se pudo quitar el vínculo. Intenta de nuevo.'
      };
    } finally {
      busyWorkoutId = null;
    }
  }

  function retry() {
    void loadSchedule(true);
  }

  function handleOnline() {
    online = true;
    void loadSchedule(true);
    void loadActivityPage(true);
  }

  function handleOffline() {
    online = false;
  }

  onMount(() => {
    online = navigator.onLine;
    if (online) {
      void loadSchedule(true);
      void loadActivityPage(true);
    } else {
      loading = false;
      activitiesLoading = false;
      error = 'Conéctate a internet para consultar tus sesiones planificadas.';
      activitiesError =
        'Conéctate a internet para consultar las actividades disponibles.';
    }
    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);
    return () => {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
    };
  });
</script>

<svelte:head>
  <title>Mamayo · Seguimiento de sesiones</title>
  <meta
    name="description"
    content="Compara tus sesiones planificadas con las actividades registradas."
  />
</svelte:head>

<div class="min-h-screen">
  <header class="border-b border-stone-200 bg-white">
    <div
      class="mx-auto flex max-w-6xl items-start justify-between gap-3 px-4 py-4 sm:items-center"
    >
      <div class="min-w-0">
        <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
          Mamayo
        </p>
        <h1 class="text-2xl font-semibold tracking-tight text-stone-900">
          Seguimiento de sesiones
        </h1>
      </div>
      <a
        href="/"
        class="shrink-0 rounded-lg px-2 py-2 text-sm font-medium text-orange-700 hover:text-orange-800 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600"
      >
        ← Volver a inicio
      </a>
    </div>
  </header>

  <main class="mx-auto max-w-6xl space-y-5 px-4 py-5 pb-10 sm:py-7">
    {#if !online}
      <p
        role="status"
        class="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900"
      >
        Sin conexión. Las sesiones y el historial necesitan internet; los cambios no se guardan sin conexión.
      </p>
    {/if}

    <section
      aria-label="Rango de fechas"
      class="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm"
    >
      <form
        class="grid grid-cols-2 gap-3 sm:grid-cols-[1fr_1fr_auto]"
        onsubmit={(event) => {
          event.preventDefault();
          void applyRange();
        }}
      >
        <label
          for="schedule-from"
          class="block text-xs font-medium text-stone-600"
        >
          Desde
          <input
            id="schedule-from"
            type="date"
            bind:value={fromDate}
            disabled={scheduleInFlight}
            class="mt-1 min-h-11 w-full rounded-xl border border-stone-300 bg-white px-3 text-sm text-stone-900 outline-none focus:border-orange-500"
          />
        </label>
        <label
          for="schedule-to"
          class="block text-xs font-medium text-stone-600"
        >
          Hasta
          <input
            id="schedule-to"
            type="date"
            bind:value={toDate}
            disabled={scheduleInFlight}
            class="mt-1 min-h-11 w-full rounded-xl border border-stone-300 bg-white px-3 text-sm text-stone-900 outline-none focus:border-orange-500"
          />
        </label>
        <button
          type="submit"
          disabled={scheduleInFlight || !online}
          class="col-span-2 min-h-11 self-end rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600 disabled:cursor-not-allowed disabled:opacity-50 sm:col-span-1"
        >
          {loading ? 'Cargando…' : 'Consultar'}
        </button>
      </form>
      {#if rangeError}
        <p role="alert" class="mt-2 text-sm text-red-700">{rangeError}</p>
      {/if}
      <p class="mt-3 text-xs leading-5 text-stone-500">
        Las sesiones sin actividad quedan pendientes de asociación; no se marcan como incumplidas.
      </p>
    </section>

    {#if activitiesError}
      <div
        role="alert"
        class="flex flex-col gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-900 sm:flex-row sm:items-center sm:justify-between"
      >
        <p>{activitiesError}</p>
        <button
          type="button"
          onclick={() => void loadActivityPage(true)}
          disabled={!online || activitiesLoading}
          class="min-h-10 shrink-0 rounded-lg border border-red-300 bg-white px-3 py-1.5 font-medium text-red-800 transition hover:bg-red-100 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-600 disabled:opacity-50"
        >
          Reintentar actividades
        </button>
      </div>
    {/if}
    {#if activitiesMoreError}
      <div
        role="alert"
        class="flex flex-col gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-900 sm:flex-row sm:items-center sm:justify-between"
      >
        <p>{activitiesMoreError}</p>
        <button
          type="button"
          onclick={() => void loadActivityPage(false)}
          disabled={!online || activitiesLoadingMore}
          class="min-h-10 shrink-0 rounded-lg border border-red-300 bg-white px-3 py-1.5 font-medium text-red-800 transition hover:bg-red-100 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-600 disabled:opacity-50"
        >
          Reintentar
        </button>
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
          class="min-h-10 shrink-0 rounded-lg border border-red-300 bg-white px-3 py-1.5 font-medium text-red-800 transition hover:bg-red-100 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-600"
        >
          Reintentar
        </button>
      </div>
    {:else if loading}
      <div class="space-y-3" aria-label="Cargando sesiones" aria-busy="true">
        {#each [1, 2, 3] as skeleton (skeleton)}
          <div
            class="h-64 animate-pulse rounded-2xl border border-stone-200 bg-white"
          ></div>
        {/each}
      </div>
    {:else if items.length === 0}
      <div
        class="rounded-2xl border border-stone-200 bg-white px-5 py-10 text-center shadow-sm"
      >
        <h2 class="text-base font-semibold text-stone-900">
          No hay sesiones para este rango
        </h2>
        <p class="mt-2 text-sm text-stone-600">
          Prueba con otras fechas o sincroniza tu calendario de entrenamiento.
        </p>
      </div>
    {:else}
      <section aria-label="Sesiones planificadas" class="space-y-3">
        {#each items as workout (workout.id)}
          {@const comparison = workout.comparison}
          {@const activity = comparison.activity}
          {@const choices = compatibleActivities(workout)}
          {@const selectedId = selectedActivityId(workout)}
          <article
            class="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm sm:p-5"
          >
            <div class="flex flex-wrap items-start justify-between gap-3">
              <div class="min-w-0">
                <p class="text-xs font-semibold uppercase tracking-wide text-orange-700">
                  {sportLabel(workout.sport_type)}
                  {#if workout.status}
                    <span class="font-normal text-stone-400">· {workout.status}</span>
                  {/if}
                </p>
                <h2 class="mt-1 break-words text-lg font-semibold leading-snug text-stone-900">
                  {workout.name}
                </h2>
                <p class="mt-1 text-sm text-stone-500">{formatDate(workout.date)}</p>
              </div>
              <span
                class="inline-flex max-w-full rounded-full px-3 py-1 text-xs font-medium {comparison.status ===
                'matched'
                  ? 'bg-emerald-50 text-emerald-800'
                  : 'bg-amber-50 text-amber-900'}"
              >
                {associationLabel(workout)}
              </span>
            </div>

            <div class="mt-4 grid grid-cols-2 gap-2 sm:gap-3">
              <section class="min-w-0 rounded-xl bg-stone-50 p-3">
                <h3 class="text-xs font-semibold uppercase tracking-wide text-stone-500">
                  Planificada
                </h3>
                <dl class="mt-2 space-y-2">
                  <div>
                    <dt class="text-[11px] text-stone-500">Duración</dt>
                    <dd class="tabular text-sm font-semibold text-stone-900">
                      {formatDuration(workout.estimated_seconds)}
                    </dd>
                  </div>
                  {#if comparison.distance_meters?.planned != null}
                    <div>
                      <dt class="text-[11px] text-stone-500">Distancia</dt>
                      <dd class="tabular text-sm font-semibold text-stone-900">
                        {formatDistance(comparison.distance_meters.planned)}
                      </dd>
                    </div>
                  {/if}
                </dl>
              </section>
              <section class="min-w-0 rounded-xl bg-stone-50 p-3">
                <h3 class="text-xs font-semibold uppercase tracking-wide text-stone-500">
                  Realizada
                </h3>
                {#if activity}
                  <p class="mt-2 truncate text-sm font-semibold text-stone-900">
                    {activity.sport_name}
                  </p>
                  <p class="mt-0.5 truncate text-xs text-stone-500">
                    {formatDateTime(activity.started_at)}
                  </p>
                  <dl class="mt-2 space-y-2">
                    <div>
                      <dt class="text-[11px] text-stone-500">Duración</dt>
                      <dd class="tabular text-sm font-semibold text-stone-900">
                        {formatDuration(activity.duration_seconds)}
                      </dd>
                    </div>
                    {#if activity.distance_meters != null}
                      <div>
                        <dt class="text-[11px] text-stone-500">Distancia</dt>
                        <dd class="tabular text-sm font-semibold text-stone-900">
                          {formatDistance(activity.distance_meters)}
                        </dd>
                      </div>
                    {/if}
                  </dl>
                  <p class="mt-2 truncate text-xs text-stone-500">
                    {formatPace(activity.avg_pace_seconds_per_km)}
                    · {formatHeartRate(activity.avg_hr)}
                  </p>
                {:else}
                  <p class="mt-2 text-sm text-stone-500">
                    Todavía no hay actividad asociada.
                  </p>
                {/if}
              </section>
            </div>

            {#if comparison.duration_seconds?.difference != null || comparison.distance_meters?.difference != null}
              <div class="mt-3 flex flex-wrap gap-2" aria-label="Diferencias">
                {#if comparison.duration_seconds?.difference != null}
                  <span class="rounded-full border border-stone-200 px-3 py-1 text-xs text-stone-700">
                    Duración {signedDuration(comparison.duration_seconds.difference)}
                  </span>
                {/if}
                {#if comparison.distance_meters?.difference != null}
                  <span class="rounded-full border border-stone-200 px-3 py-1 text-xs text-stone-700">
                    Distancia {signedDistance(comparison.distance_meters.difference)}
                  </span>
                {/if}
              </div>
            {/if}

            {#if comparison.phases.length > 0}
              <details class="mt-4 border-t border-stone-100 pt-3">
                <summary
                  class="cursor-pointer rounded-md text-sm font-medium text-stone-700 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600"
                >
                  Ver detalle por fases ({comparison.phases.length})
                </summary>
                <ul class="mt-3 space-y-2">
                  {#each comparison.phases as phase, index (phase.key)}
                    <li
                      class="grid grid-cols-[minmax(0,1fr)_minmax(0,1fr)] gap-3 rounded-xl bg-stone-50 px-3 py-2.5 text-sm"
                    >
                      <div class="min-w-0">
                        <p class="text-[11px] font-medium uppercase tracking-wide text-stone-500">
                          Objetivo
                        </p>
                        <p class="mt-1 break-words font-medium text-stone-800">
                          {phase.label}
                        </p>
                        <p class="mt-0.5 break-words text-xs text-stone-500">
                          {targetLabel(workout, index)}
                        </p>
                      </div>
                      <div class="min-w-0">
                        <p class="text-[11px] font-medium uppercase tracking-wide text-stone-500">
                          Medido
                        </p>
                        <p class="mt-1 break-words text-sm text-stone-800">
                          {phaseMeasurement(phase)}
                        </p>
                      </div>
                    </li>
                  {/each}
                </ul>
              </details>
            {/if}

            <div class="mt-4 border-t border-stone-100 pt-4">
              {#if activitiesLoading}
                <p class="text-sm text-stone-500">Cargando actividades disponibles…</p>
              {:else}
                <label
                  for="activity-choice-{workout.id}"
                  class="block text-sm font-medium text-stone-700"
                >
                  Actividad compatible
                  <select
                    id="activity-choice-{workout.id}"
                    value={selectedId}
                    onchange={(event) => {
                      selectedByWorkout = {
                        ...selectedByWorkout,
                        [workout.id]: event.currentTarget.value
                      };
                      actionErrors = { ...actionErrors, [workout.id]: '' };
                      actionNotices = { ...actionNotices, [workout.id]: '' };
                    }}
                    disabled={!online || busyWorkoutId !== null}
                    class="mt-1 min-h-11 w-full rounded-xl border border-stone-300 bg-white px-3 py-2 text-sm text-stone-900 outline-none focus:border-orange-500 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600 disabled:bg-stone-100"
                  >
                    <option value="">
                      {workout.sport_type == null
                        ? 'No se conoce el deporte de esta sesión'
                        : choices.length
                          ? 'Selecciona una actividad'
                          : 'No hay actividades compatibles cargadas'}
                    </option>
                    {#each choices as choice (choice.id)}
                      <option value={choice.id}>{activityOptionLabel(choice)}</option>
                    {/each}
                  </select>
                </label>

                {#if workout.sport_type == null}
                  <p class="mt-1 text-xs text-stone-500">
                    No se puede validar la compatibilidad hasta identificar el deporte planificado.
                  </p>
                {:else if hasMoreActivities}
                  <button
                    type="button"
                    onclick={() => void loadActivityPage(false)}
                    disabled={activitiesLoadingMore || !online}
                    class="mt-2 min-h-10 text-sm font-medium text-orange-700 underline decoration-orange-300 underline-offset-2 disabled:opacity-50"
                  >
                    {activitiesLoadingMore
                      ? 'Cargando actividades…'
                      : 'Cargar más actividades'}
                  </button>
                {:else if choices.length === 0 && activityItems.length === 0}
                  <p class="mt-1 text-xs text-stone-500">
                    No hay actividades activas para asociar.
                  </p>
                {/if}

                <div class="mt-3 flex flex-wrap gap-2">
                  <button
                    type="button"
                    onclick={() => void linkActivity(workout)}
                    disabled={!online ||
                      busyWorkoutId !== null ||
                      !selectedId ||
                      (comparison.association_source === 'manual' &&
                        selectedId === String(activity?.id))}
                    class="min-h-11 flex-1 rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600 disabled:cursor-not-allowed disabled:opacity-50 sm:flex-none"
                  >
                    {busyWorkoutId === workout.id
                      ? 'Guardando…'
                      : comparison.association_source === 'manual' &&
                          selectedId === String(activity?.id)
                        ? 'Vínculo manual guardado'
                        : activity
                          ? 'Cambiar vínculo'
                          : 'Vincular actividad'}
                  </button>
                  {#if activity}
                    <button
                      type="button"
                      onclick={() => void unlinkActivity(workout)}
                      disabled={!online || busyWorkoutId !== null}
                      class="min-h-11 rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600 disabled:cursor-not-allowed disabled:opacity-50"
                    >
                      Quitar vínculo
                    </button>
                  {/if}
                </div>
              {/if}

              {#if actionErrors[workout.id]}
                <p role="alert" class="mt-2 text-sm text-red-700">
                  {actionErrors[workout.id]}
                </p>
              {/if}
              {#if actionNotices[workout.id]}
                <p role="status" class="mt-2 text-sm text-emerald-800">
                  {actionNotices[workout.id]}
                </p>
              {/if}
            </div>
          </article>
        {/each}
      </section>

      {#if moreError}
        <div
          role="alert"
          class="flex flex-col gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-900 sm:flex-row sm:items-center sm:justify-between"
        >
          <p>{moreError}</p>
          <button
            type="button"
            onclick={() => void loadSchedule(false)}
            class="min-h-10 rounded-lg border border-red-300 bg-white px-3 py-1.5 font-medium text-red-800 focus-visible:outline focus-visible:outline-2 focus-visible:outline-orange-600"
          >
            Reintentar
          </button>
        </div>
      {/if}
      {#if hasMore}
        <div class="flex justify-center">
          <button
            type="button"
            onclick={() => void loadSchedule(false)}
            disabled={loadingMore || !online}
            class="min-h-11 rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {loadingMore ? 'Cargando sesiones…' : 'Cargar más sesiones'}
          </button>
        </div>
      {/if}
    {/if}
  </main>
</div>
