<script lang="ts">
  import { dev } from '$app/environment';
  import { afterNavigate, goto } from '$app/navigation';
  import { onMount } from 'svelte';

  import { fetchAuthStatus, fetchProfile } from '$lib/api/client';
  import '../app.css';

  let { children } = $props();
  let ready = $state(false);

  async function guardSession() {
    const path = window.location.pathname;
    if (path === '/login') {
      ready = true;
      return;
    }
    ready = false;
    try {
      const status = await fetchAuthStatus();
      if (!status.authenticated) {
        const next = `${path}${window.location.search}`;
        await goto(`/login?next=${encodeURIComponent(next)}`, {
          replaceState: true
        });
        ready = true;
        return;
      }
      const profile = await fetchProfile();
      if (profile.onboarding_required && path !== '/onboarding') {
        await goto('/onboarding', { replaceState: true });
        ready = true;
        return;
      }
      if (!profile.onboarding_required && path === '/onboarding') {
        await goto('/', { replaceState: true });
        ready = true;
        return;
      }
    } catch {
      // La API puede estar caída; cada pantalla muestra su propio error.
    }
    ready = true;
  }

  afterNavigate(() => {
    void guardSession();
  });

  onMount(() => {
    if (window.location.pathname === '/login') {
      ready = true;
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
