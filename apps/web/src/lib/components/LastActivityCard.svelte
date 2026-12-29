<script lang="ts">
  import type { ActivitySummary } from '$lib/api/client';
  import {
    formatDateTime,
    formatDistance,
    formatDuration,
    formatHeartRate,
    formatPace
  } from '$lib/format';

  let {
    activity,
    onOpen
  }: {
    activity: ActivitySummary | null;
    onOpen: () => void;
  } = $props();
</script>

{#if activity}
  <article class="relative rounded-2xl border border-stone-200 bg-white shadow-sm">
    <button
      type="button"
      onclick={onOpen}
      aria-label={`Abrir análisis de la última actividad: ${activity.sport_name}`}
      class="block w-full cursor-pointer rounded-2xl p-4 text-left transition hover:bg-stone-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600"
    >
      <p class="pr-20 text-xs font-medium uppercase tracking-wide text-stone-500">
        Última actividad
      </p>
      <p class="mt-2 truncate text-lg font-semibold text-stone-900">
        {activity.sport_name}
      </p>
      <p class="mt-1 text-sm text-stone-500">
        {formatDateTime(activity.started_at)}
      </p>
      <dl class="mt-3 grid grid-cols-2 gap-x-3 gap-y-2 text-sm">
        <div>
          <dt class="text-[11px] text-stone-500">Distancia</dt>
          <dd class="tabular font-medium text-stone-900">
            {formatDistance(activity.distance_meters)}
          </dd>
        </div>
        <div>
          <dt class="text-[11px] text-stone-500">Duración</dt>
          <dd class="tabular font-medium text-stone-900">
            {formatDuration(activity.duration_seconds)}
          </dd>
        </div>
        <div>
          <dt class="text-[11px] text-stone-500">Ritmo</dt>
          <dd class="tabular font-medium text-stone-900">
            {formatPace(activity.avg_pace_seconds_per_km)}
          </dd>
        </div>
        <div>
          <dt class="text-[11px] text-stone-500">FC media</dt>
          <dd class="tabular font-medium text-stone-900">
            {formatHeartRate(activity.avg_hr)}
          </dd>
        </div>
      </dl>
    </button>
    <a
      href="/activities"
      class="absolute right-4 top-4 z-10 rounded text-xs font-medium text-orange-700 hover:text-orange-800 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600"
    >
      Ver todas
    </a>
  </article>
{:else}
  <article class="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
    <div class="flex items-start justify-between gap-2">
      <p class="text-xs font-medium uppercase tracking-wide text-stone-500">
        Última actividad
      </p>
      <a
        href="/activities"
        class="shrink-0 text-xs font-medium text-orange-700 hover:text-orange-800"
      >
        Ver todas
      </a>
    </div>
    <p class="mt-2 text-lg font-semibold text-stone-500">
      Sin actividades todavía
    </p>
  </article>
{/if}
