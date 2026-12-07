<script lang="ts">
  import { onMount } from 'svelte';

  import { COROS_DASHBOARD_URL } from '$lib/dashboard';

  let {
    nickname,
    email,
    syncing = false,
    loggingOut = false,
    hasUnreadChangelog = false,
    onSync,
    onLogout
  }: {
    nickname?: string | null;
    email?: string | null;
    syncing?: boolean;
    loggingOut?: boolean;
    hasUnreadChangelog?: boolean;
    onSync?: () => void;
    onLogout?: () => void;
  } = $props();

  let open = $state(false);
  let root = $state<HTMLDivElement | null>(null);

  function close() {
    open = false;
  }

  function onDocumentClick(event: MouseEvent) {
    if (root && !root.contains(event.target as Node)) close();
  }

  function onKeydown(event: KeyboardEvent) {
    if (event.key === 'Escape') close();
  }

  onMount(() => {
    document.addEventListener('click', onDocumentClick);
    document.addEventListener('keydown', onKeydown);
    return () => {
      document.removeEventListener('click', onDocumentClick);
      document.removeEventListener('keydown', onKeydown);
    };
  });
</script>

<div class="relative" bind:this={root}>
  <button
    type="button"
    onclick={() => (open = !open)}
    aria-expanded={open}
    aria-haspopup="menu"
    aria-label="Menú de usuario"
    title="Menú de usuario"
    class="flex h-10 w-10 items-center justify-center rounded-xl border border-stone-300 bg-white text-stone-600 transition hover:bg-stone-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600"
  >
    <img
      src="/brand/zancada/zancada-oscuro.svg"
      alt=""
      aria-hidden="true"
      class="h-8 w-8"
    />
  </button>

  {#if open}
    <div
      role="menu"
      aria-label="Acciones de usuario"
      class="absolute right-0 z-50 mt-2 w-64 overflow-hidden rounded-2xl border border-stone-200 bg-white shadow-xl"
    >
      <a
        href="/profile"
        role="menuitem"
        class="block border-b border-stone-100 px-4 py-3 transition hover:bg-stone-50"
      >
        <p class="truncate text-sm font-semibold text-stone-900">
          {nickname || 'Perfil'}
        </p>
        {#if email}
          <p class="mt-0.5 truncate text-xs text-stone-500">{email}</p>
        {/if}
      </a>
      <a
        href="/novedades"
        role="menuitem"
        onclick={close}
        class="flex w-full items-center gap-2 border-b border-stone-100 px-4 py-3 text-left text-sm text-stone-700 transition hover:bg-stone-50"
      >
        <span>Novedades</span>
        {#if hasUnreadChangelog}
          <span
            aria-hidden="true"
            class="ml-auto h-2 w-2 rounded-full bg-orange-600"
          ></span>
          <span class="sr-only">Hay novedades sin leer</span>
        {/if}
      </a>
      <a
        href="/competitions"
        role="menuitem"
        onclick={close}
        class="flex w-full items-center gap-2 border-b border-stone-100 px-4 py-3 text-left text-sm text-stone-700 transition hover:bg-stone-50"
      >
        Competencias
      </a>
      <button
        type="button"
        role="menuitem"
        onclick={() => {
          close();
          onSync?.();
        }}
        disabled={syncing}
        class="flex w-full items-center gap-2 px-4 py-3 text-left text-sm text-stone-700 transition hover:bg-stone-50 disabled:opacity-50"
      >
        {syncing ? 'Sincronizando…' : 'Sincronizar'}
      </button>
      <a
        href="/settings/ai"
        role="menuitem"
        onclick={close}
        class="flex w-full items-center gap-2 px-4 py-3 text-left text-sm text-stone-700 transition hover:bg-stone-50"
      >
        Ajustes de IA
      </a>
      <a
        href={COROS_DASHBOARD_URL}
        target="_blank"
        rel="noopener noreferrer"
        role="menuitem"
        class="flex w-full items-center gap-2 px-4 py-3 text-left text-sm text-stone-700 transition hover:bg-stone-50"
      >
        Abrir COROS
      </a>
      <button
        type="button"
        role="menuitem"
        onclick={() => {
          close();
          onLogout?.();
        }}
        disabled={loggingOut}
        class="flex w-full items-center gap-2 border-t border-stone-100 px-4 py-3 text-left text-sm text-stone-700 transition hover:bg-stone-50 disabled:opacity-50"
      >
        {loggingOut ? 'Saliendo…' : 'Salir'}
      </button>
    </div>
  {/if}
</div>
