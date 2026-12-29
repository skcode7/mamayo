<script lang="ts">
  import type { WorkoutSuggestion } from '$lib/api/client';
  import { formatDate, formatDuration } from '$lib/format';

  const PHASE_LABELS: Record<string, string> = {
    warmup: 'Calentamiento',
    work: 'Trabajo',
    recovery: 'Recuperación',
    cooldown: 'Enfriamiento',
    block: 'Bloque'
  };

  let {
    suggestion,
    generating = false,
    deciding = false,
    error = null,
    configRequired = false,
    onGenerate,
    onApprove,
    onDismiss
  }: {
    suggestion: WorkoutSuggestion | null;
    generating?: boolean;
    deciding?: boolean;
    error?: string | null;
    configRequired?: boolean;
    onGenerate: () => void;
    onApprove: () => void;
    onDismiss: () => void;
  } = $props();

  function text(value: unknown): string {
    return typeof value === 'string' || typeof value === 'number'
      ? String(value)
      : '';
  }

  function phaseLabel(kind: unknown): string {
    const key = text(kind);
    return PHASE_LABELS[key] ?? key;
  }

  function phaseAmount(phase: Record<string, unknown>): string {
    const target = text(phase.target);
    if (target) return target;
    const distance = phase.distance_meters;
    if (typeof distance === 'number') {
      return distance >= 1000
        ? `${(distance / 1000).toFixed(2).replace('.', ',')} km`
        : `${Math.round(distance)} m`;
    }
    const duration = phase.duration_seconds;
    if (typeof duration === 'number') return formatDuration(duration);
    return '—';
  }
</script>

{#if !suggestion && !generating && !error && !configRequired}
  <button
    type="button"
    onclick={onGenerate}
    class="block w-full cursor-pointer rounded-2xl border border-stone-200 bg-white p-4 text-left shadow-sm transition hover:border-stone-300 hover:bg-stone-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600"
  >
    <p class="text-xs font-medium uppercase tracking-wide text-stone-500">
      Sugerencia de workout
    </p>
    <p class="mt-2 text-sm text-stone-600">
      No hay sesión planificada para mañana. Puedo proponer una según tu perfil,
      preferencias y carga reciente.
    </p>
    <span class="mt-3 inline-flex text-sm font-medium text-orange-700">
      Generar sugerencia →
    </span>
  </button>
{:else}
  <article class="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
    <div class="flex flex-wrap items-baseline justify-between gap-2">
      <p class="text-xs font-medium uppercase tracking-wide text-stone-500">
        Sugerencia de workout
      </p>
      {#if suggestion}
        <span class="text-xs text-stone-400">
          {formatDate(suggestion.target_date)}
        </span>
      {/if}
    </div>

    {#if generating}
      <p class="mt-2 text-sm text-stone-500">Generando sugerencia…</p>
    {:else if error}
      <p role="alert" class="mt-2 text-sm text-red-700">{error}</p>
      {#if configRequired}
        <a
          href="/settings/ai"
          class="mt-2 inline-flex text-sm font-medium text-orange-700 hover:text-orange-800"
        >
          Configurar Generación de workouts →
        </a>
      {:else}
        <button
          type="button"
          onclick={onGenerate}
          class="mt-3 rounded-xl bg-stone-900 px-3 py-2 text-sm font-medium text-white transition hover:bg-stone-800"
        >
          Reintentar
        </button>
      {/if}
    {:else if !suggestion}
      <p class="mt-2 text-sm text-stone-600">
        La generación no está configurada todavía.
      </p>
      <a
        href="/settings/ai"
        class="mt-2 inline-flex text-sm font-medium text-orange-700 hover:text-orange-800"
      >
        Configurar Generación de workouts →
      </a>
    {:else if suggestion.status === 'failed'}
      <p class="mt-2 text-sm text-red-700">
        La última generación no produjo una sugerencia válida.
      </p>
      <button
        type="button"
        onclick={onGenerate}
        class="mt-3 rounded-xl bg-stone-900 px-3 py-2 text-sm font-medium text-white transition hover:bg-stone-800"
      >
        Regenerar
      </button>
    {:else}
      <div class="mt-2 flex flex-wrap items-start justify-between gap-2">
        <div class="min-w-0">
          <p class="truncate text-lg font-semibold text-stone-900">
            {suggestion.title}
          </p>
          <p class="mt-0.5 text-sm text-stone-500">
            {suggestion.summary}
          </p>
        </div>
        <div class="flex shrink-0 flex-wrap gap-1.5">
          {#if suggestion.status === 'approved'}
            <span class="rounded-full bg-emerald-100 px-2 py-0.5 text-[11px] font-medium text-emerald-800">
              Aprobada
            </span>
          {/if}
          {#if suggestion.scheduled_workout_id}
            <span class="rounded-full bg-stone-100 px-2 py-0.5 text-[11px] font-medium text-stone-700">
              Sesión local
            </span>
          {/if}
        </div>
      </div>

      <dl class="mt-3 grid grid-cols-2 gap-x-3 gap-y-2 text-sm">
        <div>
          <dt class="text-[11px] text-stone-500">Duración</dt>
          <dd class="tabular font-medium text-stone-900">
            {formatDuration(suggestion.duration_seconds)}
          </dd>
        </div>
        <div>
          <dt class="text-[11px] text-stone-500">Intensidad</dt>
          <dd class="font-medium text-stone-900">
            {suggestion.intensity || '—'}
          </dd>
        </div>
      </dl>

      {#if suggestion.phases.length}
        <ol class="mt-3 space-y-1.5">
          {#each suggestion.phases as phase, index (index)}
            <li class="flex items-baseline justify-between gap-3 text-sm">
              <span class="min-w-0 truncate text-stone-700">
                {phaseLabel(phase.kind)}
                {#if text(phase.notes)}
                  <span class="text-xs text-stone-400">· {text(phase.notes)}</span>
                {/if}
              </span>
              <span class="tabular shrink-0 text-stone-900">
                {phaseAmount(phase)}
                {#if text(phase.intensity)}
                  <span class="text-xs text-stone-500"> · {text(phase.intensity)}</span>
                {/if}
              </span>
            </li>
          {/each}
        </ol>
      {/if}

      <details class="mt-3">
        <summary class="cursor-pointer text-xs font-medium text-stone-600">
          Por qué esta sesión
        </summary>
        <p class="mt-1 text-sm text-stone-600">{suggestion.rationale}</p>
      </details>

      {#if suggestion.status === 'approved'}
        <p class="mt-3 rounded-xl bg-emerald-50 px-3 py-2 text-xs text-emerald-900">
          Aprobada y guardada como sesión local. Se enviará a COROS en una fase
          posterior.
        </p>
      {:else if suggestion.status === 'pending'}
        <div class="mt-3 flex flex-wrap gap-2">
          <button
            type="button"
            onclick={onApprove}
            disabled={deciding}
            class="rounded-xl bg-stone-900 px-3 py-2 text-sm font-medium text-white transition hover:bg-stone-800 disabled:opacity-50"
          >
            {deciding ? 'Guardando…' : 'Aprobar'}
          </button>
          <button
            type="button"
            onclick={onDismiss}
            disabled={deciding}
            class="rounded-xl border border-stone-300 bg-white px-3 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50 disabled:opacity-50"
          >
            Descartar
          </button>
          <button
            type="button"
            onclick={onGenerate}
            disabled={deciding}
            class="rounded-xl px-3 py-2 text-sm font-medium text-stone-600 transition hover:text-stone-900 disabled:opacity-50"
          >
            Regenerar
          </button>
        </div>
      {/if}
    {/if}
  </article>
{/if}
