<script lang="ts">
  import type { ScheduledWorkoutSummary } from '$lib/api/client';
  import { formatDate, formatDuration } from '$lib/format';

  let { workout }: { workout: ScheduledWorkoutSummary } = $props();
</script>

<li class="flex items-center justify-between gap-4 border-b border-stone-100 py-3 last:border-0">
  <div class="min-w-0">
    <p class="truncate font-medium text-stone-900">{workout.name}</p>
    <p class="mt-0.5 text-sm text-stone-500">
      {formatDate(workout.date)}
      {#if workout.status}
        · {workout.status}
      {/if}
    </p>
  </div>
  <p class="tabular shrink-0 text-sm text-stone-500">
    {formatDuration(workout.estimated_seconds)}
  </p>
</li>
