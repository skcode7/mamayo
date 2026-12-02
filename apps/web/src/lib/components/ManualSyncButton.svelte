<script lang="ts">
  import {
    ApiError,
    syncAll,
    type ManualSyncResult
  } from '$lib/api/client';

  let {
    onstart,
    onsynced,
    onerror
  }: {
    onstart?: () => void;
    onsynced?: (result: ManualSyncResult) => void;
    onerror?: (message: string) => void;
  } = $props();

  let syncing = $state(false);

  async function run() {
    if (syncing) return;

    onstart?.();

    if (typeof navigator !== 'undefined' && !navigator.onLine) {
      onerror?.('Sin conexión. No se puede sincronizar con COROS.');
      return;
    }

    syncing = true;
    try {
      const result = await syncAll();
      onsynced?.(result);
    } catch (cause) {
      onerror?.(
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo sincronizar con COROS. Intenta de nuevo.'
      );
    } finally {
      syncing = false;
    }
  }
</script>

<button
  type="button"
  onclick={() => void run()}
  disabled={syncing}
  aria-busy={syncing}
  aria-label={syncing
    ? 'Sincronizando todas las actividades con COROS'
    : 'Sincronizar todo con COROS'}
  title="Sincronizar todo con COROS"
  class="inline-flex min-h-10 items-center gap-2 rounded-xl bg-stone-900 px-3 py-2 text-sm font-medium text-white transition hover:bg-stone-800 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600 disabled:cursor-not-allowed disabled:opacity-60"
>
  {#if syncing}
    <svg
      aria-hidden="true"
      viewBox="0 0 24 24"
      class="h-4 w-4 animate-spin"
      fill="none"
      stroke="currentColor"
      stroke-width="2"
      stroke-linecap="round"
    >
      <path d="M21 12a9 9 0 1 1-2.64-6.36" />
    </svg>
  {:else}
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
      <path d="M20 11a8 8 0 0 0-14.9-4M4 4v5h5" />
      <path d="M4 13a8 8 0 0 0 14.9 4M20 20v-5h-5" />
    </svg>
  {/if}
  <span>{syncing ? 'Sincronizando…' : 'Sincronizar'}</span>
</button>
