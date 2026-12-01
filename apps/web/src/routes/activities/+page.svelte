<script lang="ts">
  import { onMount } from 'svelte';

  import {
    ApiError,
    fetchActivities,
    type Activity
  } from '$lib/api/client';
  import {
    formatDateTime,
    formatDistance,
    formatDuration,
    formatHeartRate,
    formatPace
  } from '$lib/format';

  const PAGE_SIZE = 20;

  let items = $state<Activity[]>([]);
  let total = $state(0);
  let offset = $state(0);
  let loading = $state(true);
  let loadingMore = $state(false);
  let error = $state<string | null>(null);
  let pageError = $state<string | null>(null);
  let sentinel = $state<HTMLDivElement | null>(null);
  let inFlight = false;

  let dialog = $state<HTMLDialogElement | null>(null);
  let dialogTitle = $state('');
  let dialogDescription = $state('');

  let hasMore = $derived(offset < total);

  async function loadPage(reset = false) {
    if (inFlight) return;
    if (!reset && !hasMore) return;

    inFlight = true;
    if (reset) {
      loading = true;
      error = null;
    } else {
      loadingMore = true;
      pageError = null;
    }

    try {
      const page = await fetchActivities(PAGE_SIZE, reset ? 0 : offset);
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
          : 'No se pudo conectar con la API.';
      if (reset) {
        error = message;
      } else {
        pageError = message;
      }
    } finally {
      inFlight = false;
      if (reset) {
        loading = false;
      } else {
        loadingMore = false;
      }
    }
  }

  function loadMore() {
    void loadPage(false);
  }

  function retry() {
    void loadPage(true);
  }

  function openAction(activity: Activity, kind: 'notes' | 'analysis') {
    const label = `${activity.sport_name} · ${formatDateTime(activity.started_at)}`;
    dialogTitle = kind === 'notes' ? 'Agregar notas' : 'Análisis con IA';
    dialogDescription =
      kind === 'notes'
        ? `Las notas de ${label} llegan en un próximo cambio. Todavía no se guarda información ni se pide micrófono.`
        : `El análisis con IA de ${label} llega en un próximo cambio. Todavía no se llama a ningún proveedor.`;
    dialog?.showModal();
  }

  function closeDialog() {
    dialog?.close();
  }

  onMount(() => {
    void loadPage(true);
  });

  $effect(() => {
    if (!sentinel || loading || loadingMore || !hasMore || pageError) return;

    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          void loadPage(false);
        }
      },
      { rootMargin: '300px' }
    );
    observer.observe(sentinel);
    return () => observer.disconnect();
  });
</script>

<svelte:head>
  <title>Mamayo · Actividades</title>
</svelte:head>

<div class="min-h-screen">
  <header class="border-b border-stone-200 bg-white">
    <div class="mx-auto max-w-6xl px-4 py-4">
      <a
        href="/"
        class="text-sm font-medium text-orange-700 hover:text-orange-800"
      >
        ← Volver al dashboard
      </a>
      <div class="mt-3 flex flex-col gap-1 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
            Mamayo
          </p>
          <h1 class="text-2xl font-semibold tracking-tight text-stone-900">
            Actividades
          </h1>
        </div>
        <p class="text-sm text-stone-500">
          {total} {total === 1 ? 'registrada' : 'registradas'}
        </p>
      </div>
    </div>
  </header>

  <main class="mx-auto max-w-6xl px-4 py-6">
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
    {:else}
      <div class="overflow-x-auto rounded-2xl border border-stone-200 bg-white shadow-sm">
        <table class="w-full min-w-[980px] text-left text-sm" aria-label="Historial de actividades">
          <thead class="bg-stone-50 text-xs uppercase tracking-wide text-stone-500">
            <tr>
              <th scope="col" class="px-4 py-3 font-medium">Fecha</th>
              <th scope="col" class="px-4 py-3 font-medium">Deporte</th>
              <th scope="col" class="px-4 py-3 text-right font-medium">Distancia</th>
              <th scope="col" class="px-4 py-3 text-right font-medium">Duración</th>
              <th scope="col" class="px-4 py-3 text-right font-medium">Ritmo</th>
              <th scope="col" class="px-4 py-3 text-right font-medium">FC</th>
              <th scope="col" class="px-4 py-3 text-center font-medium">FIT</th>
              <th scope="col" class="px-4 py-3 text-right font-medium">Acciones</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-stone-100">
            {#if loading}
              {#each [1, 2, 3, 4, 5] as row (row)}
                <tr>
                  <td colspan="8" class="px-4 py-4">
                    <div class="h-5 animate-pulse rounded bg-stone-100"></div>
                  </td>
                </tr>
              {/each}
            {:else if items.length === 0}
              <tr>
                <td colspan="8" class="px-4 py-10 text-center text-stone-500">
                  Todavía no hay actividades registradas.
                </td>
              </tr>
            {:else}
              {#each items as activity (activity.id)}
                <tr class="hover:bg-stone-50">
                  <td class="whitespace-nowrap px-4 py-3 text-stone-600">
                    {formatDateTime(activity.started_at)}
                  </td>
                  <td class="px-4 py-3 font-medium text-stone-900">
                    {activity.sport_name}
                  </td>
                  <td class="tabular px-4 py-3 text-right text-stone-700">
                    {formatDistance(activity.distance_meters)}
                  </td>
                  <td class="tabular px-4 py-3 text-right text-stone-700">
                    {formatDuration(activity.duration_seconds)}
                  </td>
                  <td class="tabular px-4 py-3 text-right text-stone-700">
                    {formatPace(activity.avg_pace_seconds_per_km)}
                  </td>
                  <td class="tabular px-4 py-3 text-right text-stone-700">
                    {formatHeartRate(activity.avg_hr)}
                  </td>
                  <td class="px-4 py-3 text-center">
                    {#if activity.has_fit_file}
                      <span class="rounded-full bg-emerald-50 px-2 py-0.5 text-xs font-medium text-emerald-700">
                        Sí
                      </span>
                    {:else}
                      <span class="text-stone-400">—</span>
                    {/if}
                  </td>
                  <td class="px-4 py-3">
                    <div class="flex justify-end gap-1">
                      <button
                        type="button"
                        onclick={() => openAction(activity, 'notes')}
                        aria-label="Agregar notas a {activity.sport_name} del {formatDateTime(activity.started_at)}"
                        title="Agregar notas"
                        class="flex h-8 w-8 items-center justify-center rounded-lg border border-stone-200 text-stone-600 transition hover:bg-stone-100"
                      >
                        <svg
                          aria-hidden="true"
                          viewBox="0 0 24 24"
                          class="h-4 w-4"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="1.8"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                        >
                          <path d="M4 20h4l10-10-4-4L4 16v4zM13 5l4 4" />
                        </svg>
                      </button>
                      <button
                        type="button"
                        onclick={() => openAction(activity, 'analysis')}
                        aria-label="Generar análisis IA de {activity.sport_name} del {formatDateTime(activity.started_at)}"
                        title="Análisis con IA"
                        class="flex h-8 w-8 items-center justify-center rounded-lg border border-stone-200 text-stone-600 transition hover:bg-stone-100"
                      >
                        <svg
                          aria-hidden="true"
                          viewBox="0 0 24 24"
                          class="h-4 w-4"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="1.8"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                        >
                          <path d="M12 3v3M12 18v3M4.2 7.2l2.1 2.1M17.7 14.7l2.1 2.1M3 12h3M18 12h3M4.2 16.8l2.1-2.1M17.7 9.3l2.1-2.1" />
                          <circle cx="12" cy="12" r="3" />
                        </svg>
                      </button>
                    </div>
                  </td>
                </tr>
              {/each}
            {/if}
          </tbody>
        </table>
      </div>

      <div bind:this={sentinel} class="h-1"></div>

      {#if pageError}
        <div
          role="alert"
          class="mt-4 flex flex-col gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-900 sm:flex-row sm:items-center sm:justify-between"
        >
          <p>{pageError}</p>
          <button
            type="button"
            onclick={loadMore}
            class="shrink-0 rounded-lg border border-red-300 bg-white px-3 py-1.5 font-medium text-red-800 transition hover:bg-red-100"
          >
            Reintentar
          </button>
        </div>
      {/if}

      {#if hasMore && !loading}
        <div class="mt-4 flex justify-center">
          <button
            type="button"
            onclick={loadMore}
            disabled={loadingMore}
            class="rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {loadingMore ? 'Cargando…' : 'Cargar más'}
          </button>
        </div>
      {/if}
    {/if}
  </main>
</div>

<dialog
  bind:this={dialog}
  class="m-auto w-[min(92vw,28rem)] rounded-2xl border border-stone-200 bg-white p-0 shadow-xl backdrop:bg-stone-900/40"
  aria-labelledby="activity-coming-soon-title"
>
  <div class="p-5">
    <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
      Próximamente
    </p>
    <h2 id="activity-coming-soon-title" class="mt-1 text-lg font-semibold text-stone-900">
      {dialogTitle}
    </h2>
    <p class="mt-2 text-sm text-stone-600">{dialogDescription}</p>
    <div class="mt-5 flex justify-end">
      <button
        type="button"
        onclick={closeDialog}
        class="rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800"
      >
        Cerrar
      </button>
    </div>
  </div>
</dialog>
