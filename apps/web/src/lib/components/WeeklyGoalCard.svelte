<script lang="ts">
  import type { WeeklyGoal } from '$lib/api/client';
  import { formatDistance, formatRange } from '$lib/format';

  let {
    goal,
    onEdit
  }: { goal: WeeklyGoal; onEdit: () => void } = $props();

  let target = $derived(goal.target_distance_meters ?? 0);
  let hasTarget = $derived(target > 0);
  let percent = $derived(
    hasTarget
      ? Math.round((goal.current_week.distance_meters / target) * 100)
      : 0
  );
  let barPercent = $derived(Math.min(100, Math.max(0, percent)));
  let completed = $derived(
    hasTarget && goal.current_week.distance_meters >= target
  );
</script>

<section
  class="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm"
  aria-label="Objetivo semanal"
>
  <div class="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
    <div>
      <p class="text-xs font-medium uppercase tracking-wide text-stone-500">
        Objetivo semanal
      </p>
      {#if hasTarget}
        <p class="tabular mt-1 text-xl font-semibold text-stone-900">
          {formatDistance(goal.current_week.distance_meters)}
          <span class="text-base font-normal text-stone-400">
            / {formatDistance(target)}
          </span>
        </p>
        <p class="mt-1 text-sm text-stone-500">
          {percent}% de la semana · {formatRange(
            goal.current_week.from,
            goal.current_week.to
          )}
        </p>
      {:else}
        <p class="mt-1 text-lg font-semibold text-stone-500">
          Sin objetivo definido
        </p>
        <p class="mt-1 text-sm text-stone-500">
          Define cuántos kilómetros quieres correr por semana.
        </p>
      {/if}
    </div>
    <button
      type="button"
      onclick={onEdit}
      aria-label={hasTarget ? 'Editar objetivo' : 'Definir objetivo'}
      title={hasTarget ? 'Editar objetivo' : 'Definir objetivo'}
      class="flex shrink-0 items-center gap-2 self-start rounded-xl border border-stone-300 bg-white p-2.5 text-sm font-medium text-stone-700 transition hover:bg-stone-50 sm:px-3 sm:py-2"
    >
      <i
        class="fi {hasTarget ? 'fi-rr-edit' : 'fi-rr-add'} text-base"
        aria-hidden="true"
      ></i>
      <span class="hidden sm:inline">
        {hasTarget ? 'Editar objetivo' : 'Definir objetivo'}
      </span>
    </button>
  </div>

  {#if hasTarget}
    <div
      class="mt-4 h-2 overflow-hidden rounded-full bg-stone-100"
      role="progressbar"
      aria-label="Avance del objetivo semanal"
      aria-valuemin="0"
      aria-valuemax="100"
      aria-valuenow={barPercent}
    >
      <div
        class="h-full rounded-full transition-all {completed
          ? 'bg-emerald-500'
          : 'bg-orange-500'}"
        style="width: {barPercent}%"
      ></div>
    </div>
  {/if}

  <p class="mt-3 text-sm text-stone-500">
    Semana anterior:
    <span class="font-medium text-stone-700">
      {formatDistance(goal.previous_week.distance_meters)}
    </span>
    · {formatRange(goal.previous_week.from, goal.previous_week.to)}
  </p>
</section>
