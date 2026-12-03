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

    if (!dev && 'serviceWorker' in navigator) {
      navigator.serviceWorker.register('/sw.js').catch((error) => {
        console.warn('No se pudo registrar el service worker', error);
      });
    }

    if (dev && 'serviceWorker' in navigator) {
      void navigator.serviceWorker
        .getRegistrations()
        .then(async (registrations) => {
          if (!registrations.length) return;
          await Promise.all(
            registrations.map((registration) => registration.unregister())
          );
          if ('caches' in window) {
            const keys = await caches.keys();
            await Promise.all(keys.map((key) => caches.delete(key)));
          }
        })
        .catch(() => {
          // El modo desarrollo no depende del service worker.
        });
    }
  });
</script>

{#if ready}
  {@render children()}
{:else}
  <div class="flex min-h-screen items-center justify-center px-4">
    <p class="text-sm text-stone-500">Comprobando sesión…</p>
  </div>
{/if}
