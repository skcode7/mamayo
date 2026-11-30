<script lang="ts">
  import type { ActivitySummary } from '$lib/api/client';
  import {
    formatDateTime,
    formatDistance,
    formatDuration,
    formatHeartRate,
    formatPace
  } from '$lib/format';

  let { activity }: { activity: ActivitySummary } = $props();
</script>

<li class="flex items-start justify-between gap-4 border-b border-stone-100 py-3 last:border-0">
  <div class="min-w-0">
    <p class="truncate font-medium text-stone-900">{activity.sport_name}</p>
    <p class="mt-0.5 text-sm text-stone-500">
      {formatDateTime(activity.started_at)}
    </p>
    <p class="mt-1 text-xs text-stone-400">
      {formatHeartRate(activity.avg_hr)}
    </p>
  </div>
  <div class="shrink-0 text-right">
    <p class="tabular font-medium text-stone-900">
      {formatDistance(activity.distance_meters)}
    </p>
    <p class="tabular mt-0.5 text-sm text-stone-500">
      {formatDuration(activity.duration_seconds)}
    </p>
    <p class="tabular mt-1 text-xs text-stone-400">
      {formatPace(activity.avg_pace_seconds_per_km)}
    </p>
  </div>
</li>
