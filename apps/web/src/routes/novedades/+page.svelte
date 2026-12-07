<script lang="ts">
  import { onMount } from 'svelte';

  import {
    changelogVersions,
    latestChangelogVersion,
    markChangelogAsSeen,
    parseInline,
    SECTION_LABELS
  } from '$lib/changelog';
  import { formatDate } from '$lib/format';

  const PAGE_SIZE = 5;

  let page = $state(0);
  let pageCount = $derived(
    Math.max(1, Math.ceil(changelogVersions.length / PAGE_SIZE))
  );
  let visibleVersions = $derived(
    changelogVersions.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE)
  );

  function goToPage(next: number) {
    page = Math.max(0, Math.min(pageCount - 1, next));
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  onMount(() => {
    markChangelogAsSeen();
  });
</script>

<svelte:head>
  <title>Mamayo · Novedades</title>
</svelte:head>

<div class="mx-auto min-h-screen max-w-3xl px-4 py-8">
  <header class="flex flex-wrap items-start justify-between gap-3">
    <div>
      <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
        Mamayo
      </p>
      <h1 class="mt-1 text-2xl font-semibold tracking-tight text-stone-900">
        Novedades
      </h1>
      <p class="mt-1 text-sm text-stone-500">
        {#if latestChangelogVersion}
          Cambios de la plataforma · versión actual {latestChangelogVersion}
        {:else}
          Cambios de la plataforma
        {/if}
      </p>
    </div>
    <a
      href="/"
      class="ml-auto shrink-0 text-sm font-medium text-orange-700 hover:text-orange-800"
    >
      ← Volver al dashboard
    </a>
  </header>

  {#if changelogVersions.length === 0}
    <p
      class="mt-6 rounded-2xl border border-stone-200 bg-white px-4 py-6 text-center text-sm text-stone-500 shadow-sm"
    >
      Todavía no hay novedades registradas.
    </p>
  {:else}
    <div class="mt-6 space-y-4">
      {#each visibleVersions as entry (entry.version)}
        <article class="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm">
          <div class="flex flex-wrap items-baseline justify-between gap-2">
            <h2 class="text-lg font-semibold tracking-tight text-stone-900">
              {entry.version}
            </h2>
            <time
              datetime={entry.date}
              class="text-xs font-medium uppercase tracking-wide text-stone-500"
            >
              {formatDate(entry.date)}
            </time>
          </div>

          <div class="mt-3 space-y-4">
            {#each entry.sections as section (section.kind)}
              <section>
                <h3
                  class="text-xs font-semibold uppercase tracking-[0.14em] text-stone-500"
                >
                  {SECTION_LABELS[section.kind]}
                </h3>
                <ul class="mt-2 space-y-2">
                  {#each section.items as item, index (`${section.kind}-${index}`)}
                    <li class="flex gap-2 text-sm leading-6 text-stone-700">
                      <span
                        aria-hidden="true"
                        class="mt-2.5 h-1 w-1 shrink-0 rounded-full bg-orange-500"
                      ></span>
                      <div class="min-w-0">
                        <p>
                          {#each parseInline(item.text) as token}
                            {#if token.type === 'code'}
                              <code
                                class="rounded bg-stone-100 px-1 py-0.5 text-[0.85em] text-stone-800"
                              >
                                {token.value}
                              </code>
                            {:else if token.type === 'strong'}
                              <strong class="font-semibold text-stone-900">
                                {token.value}
                              </strong>
                            {:else}
                              {token.value}
                            {/if}
                          {/each}
                        </p>
                        {#if item.change}
                          <p class="mt-1 text-xs text-stone-400">
                            <code>{item.change}</code>
                          </p>
                        {/if}
                      </div>
                    </li>
                  {/each}
                </ul>
              </section>
            {/each}
          </div>
        </article>
      {/each}
    </div>

    {#if pageCount > 1}
      <nav
        aria-label="Paginación de novedades"
        class="mt-6 flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-stone-200 bg-white p-3 shadow-sm"
      >
        <button
          type="button"
          onclick={() => goToPage(page - 1)}
          disabled={page === 0}
          class="rounded-xl border border-stone-300 bg-white px-3 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50 disabled:opacity-40"
        >
          ← Anterior
        </button>
        <p class="text-xs text-stone-500">
          Página {page + 1} de {pageCount}
        </p>
        <button
          type="button"
          onclick={() => goToPage(page + 1)}
          disabled={page >= pageCount - 1}
          class="rounded-xl border border-stone-300 bg-white px-3 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50 disabled:opacity-40"
        >
          Siguiente →
        </button>
      </nav>
    {/if}
  {/if}
</div>
