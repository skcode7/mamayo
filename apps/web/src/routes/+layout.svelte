<script lang="ts">
  import { dev } from '$app/environment';
  import { goto } from '$app/navigation';
  import { onMount } from 'svelte';

  import { fetchAuthStatus } from '$lib/api/client';
  import '../app.css';

  let { children } = $props();
  let ready = $state(false);

  async function guardSession() {
    try {
      const status = await fetchAuthStatus();
      if (!status.authenticated) {
        const next = `${window.location.pathname}${window.location.search}`;
        await goto(`/login?next=${encodeURIComponent(next)}`, {
          replaceState: true
        });
        ready = true;
        return;
      }
    } catch {
      // La API puede estar caída; cada pantalla muestra su propio error.
    }
    ready = true;
  }

  onMount(() => {
    if (window.location.pathname === '/login') {
      ready = true;
    } else {
      void guardSession();
    }

    const handleUnauthorized = () => {
      const next = `${window.location.pathname}${window.location.search}`;
      void goto(`/login?next=${encodeURIComponent(next)}`, {
        replaceState: true
      });
    };
    window.addEventListener('mamayo:unauthorized', handleUnauthorized);

    if (!dev && 'serviceWorker' in navigator) {
      navigator.serviceWorker.register('/sw.js').catch((error) => {
        console.warn('No se pudo registrar el service worker', error);
      });
    }

    return () => {
      window.removeEventListener('mamayo:unauthorized', handleUnauthorized);
    };
  });
</script>

{#if ready}
  {@render children()}
{:else}
  <div class="flex min-h-screen items-center justify-center px-4">
    <p class="text-sm text-stone-500">Comprobando sesión…</p>
  </div>
{/if}
