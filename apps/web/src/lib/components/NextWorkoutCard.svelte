<script lang="ts">
  import type { ScheduledWorkoutSummary } from '$lib/api/client';
  import { COROS_SCHEDULE_URL, scheduledWorkoutLabel } from '$lib/dashboard';
  import { formatDate, formatDuration } from '$lib/format';

  let { workout }: { workout: ScheduledWorkoutSummary | null } = $props();
</script>

<article class="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
  <p class="text-xs font-medium uppercase tracking-wide text-stone-500">
    Próximo workout
  </p>
  {#if workout}
    <p class="mt-2 truncate text-lg font-semibold text-stone-900">
      {scheduledWorkoutLabel(workout.name, workout.sport_type)}
    </p>
    <p class="mt-1 text-sm text-stone-500">
      {formatDate(workout.date)}
      {#if workout.estimated_seconds}
        · {formatDuration(workout.estimated_seconds)}
      {/if}
    </p>
    {#if workout.origin === 'app'}
      <span
        class="mt-2 inline-flex rounded-full bg-stone-100 px-2 py-0.5 text-[11px] font-medium text-stone-700"
      >
        Generada por la app
      </span>
    {/if}
  {:else}
    <p class="mt-2 text-lg font-semibold text-stone-500">
      Sin sesión planificada
    </p>
  {/if}
  <a
    href={COROS_SCHEDULE_URL}
    target="_blank"
    rel="noopener noreferrer"
    class="mt-3 inline-flex text-sm font-medium text-orange-700 hover:text-orange-800"
  >
    Ver todos →
  </a>
</article>
