<script lang="ts">
  import { onMount } from 'svelte';

  import {
    ApiError,
    fetchCompetitions,
    type Competition
  } from '$lib/api/client';
  import {
    formatDate,
    formatDistance,
    formatDuration,
    formatPace
  } from '$lib/format';

  const PAGE_SIZE = 20;

  let items = $state<Competition[]>([]);
  let total = $state(0);
  let offset = $state(0);
  let loading = $state(true);
  let loadingMore = $state(false);
  let error = $state<string | null>(null);
  let pageError = $state<string | null>(null);
  let sentinel = $state<HTMLDivElement | null>(null);
  let inFlight = false;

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
      const page = await fetchCompetitions(
        PAGE_SIZE,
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
  <title>Mamayo · Competencias</title>
</svelte:head>

<div class="min-h-screen">
  <header class="border-b border-stone-200 bg-white">
    <div class="mx-auto max-w-6xl px-4 py-4">
      <div
        class="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between"
      >
        <div>
          <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
            Mamayo
          </p>
          <h1 class="text-2xl font-semibold tracking-tight text-stone-900">
            Competencias
          </h1>
        </div>
        <a
          href="/"
          class="shrink-0 text-sm font-medium text-orange-700 hover:text-orange-800"
        >
          ← Volver al dashboard
        </a>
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
      <div class="hidden overflow-x-auto rounded-2xl border border-stone-200 bg-white shadow-sm md:block">
        <table class="w-full min-w-[720px] text-left text-sm" aria-label="Historial de competencias">
          <thead class="bg-stone-50 text-xs uppercase tracking-wide text-stone-500">
            <tr>
              <th scope="col" class="px-4 py-3 font-medium">Fecha</th>
              <th scope="col" class="px-4 py-3 font-medium">Competencia</th>
              <th scope="col" class="px-4 py-3 font-medium">Disciplina</th>
              <th scope="col" class="px-4 py-3 text-right font-medium">Distancia</th>
              <th scope="col" class="px-4 py-3 text-right font-medium">Tiempo</th>
              <th scope="col" class="px-4 py-3 text-right font-medium">Ritmo</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-stone-100">
            {#if loading}
              {#each [1, 2, 3, 4, 5] as row (row)}
                <tr>
                  <td colspan="6" class="px-4 py-4">
                    <div class="h-5 animate-pulse rounded bg-stone-100"></div>
                  </td>
                </tr>
              {/each}
            {:else if items.length === 0}
              <tr>
                <td colspan="6" class="px-4 py-10 text-center text-stone-500">
                  Todavía no hay competencias registradas.
                </td>
              </tr>
            {:else}
              {#each items as competition (competition.id)}
                <tr class="hover:bg-stone-50">
                  <td class="whitespace-nowrap px-4 py-3 text-stone-600">
                    {formatDate(competition.date)}
                  </td>
                  <td class="px-4 py-3 font-medium text-stone-900">
                    {competition.name}
                  </td>
                  <td class="px-4 py-3 capitalize text-stone-600">
                    {competition.discipline ?? '—'}
                  </td>
                  <td class="tabular px-4 py-3 text-right text-stone-700">
                    {formatDistance(competition.distance_meters)}
                  </td>
                  <td class="tabular px-4 py-3 text-right text-stone-700">
                    {formatDuration(competition.official_time_seconds)}
                  </td>
                  <td class="tabular px-4 py-3 text-right text-stone-700">
                    {formatPace(competition.pace_seconds_per_km)}
                  </td>
                </tr>
              {/each}
            {/if}
          </tbody>
        </table>
      </div>

      <div class="space-y-3 md:hidden">
        {#if loading}
          {#each [1, 2, 3] as row (row)}
            <div class="h-28 animate-pulse rounded-2xl border border-stone-200 bg-white"></div>
          {/each}
        {:else if items.length === 0}
          <p class="rounded-2xl border border-stone-200 bg-white px-4 py-10 text-center text-sm text-stone-500">
            Todavía no hay competencias registradas.
          </p>
        {:else}
          <ul class="space-y-3">
            {#each items as competition (competition.id)}
              <li class="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
                <p class="font-semibold text-stone-900">{competition.name}</p>
                <div class="mt-3 grid grid-cols-2 gap-3">
                  <div>
                    <p class="text-xs uppercase tracking-wide text-stone-500">Fecha</p>
                    <p class="tabular mt-1 text-sm text-stone-700">{formatDate(competition.date)}</p>
                  </div>
                  <div class="text-right">
                    <p class="text-xs uppercase tracking-wide text-stone-500">Ritmo</p>
                    <p class="tabular mt-1 text-sm text-stone-700">{formatPace(competition.pace_seconds_per_km)}</p>
                  </div>
                </div>
                <p class="mt-3 text-xs text-stone-500">
                  {competition.discipline ?? '—'}
                  · {formatDistance(competition.distance_meters)}
                  · {formatDuration(competition.official_time_seconds)}
                </p>
              </li>
            {/each}
          </ul>
        {/if}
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
