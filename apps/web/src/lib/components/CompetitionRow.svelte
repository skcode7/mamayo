<script lang="ts">
  import type { CompetitionSummary } from '$lib/api/client';
  import {
    formatDate,
    formatDistance,
    formatDuration,
    formatPace
  } from '$lib/format';

  let { competition }: { competition: CompetitionSummary } = $props();
</script>

<li class="border-b border-stone-100 py-3 last:border-0">
  <div class="flex items-start justify-between gap-4">
    <div class="min-w-0">
      <p class="truncate font-medium text-stone-900">{competition.name}</p>
      <p class="mt-0.5 text-sm text-stone-500">
        {formatDate(competition.date)}
        {#if competition.discipline}
          · {competition.discipline}
        {/if}
      </p>
    </div>
    <div class="shrink-0 text-right">
      <p class="tabular font-medium text-stone-900">
        {formatDistance(competition.distance_meters)}
      </p>
      <p class="tabular mt-0.5 text-sm text-stone-500">
        {formatDuration(competition.official_time_seconds)}
      </p>
      <p class="tabular mt-1 text-xs text-stone-400">
        {formatPace(competition.pace_seconds_per_km)}
      </p>
    </div>
  </div>
</li>
