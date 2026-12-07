<script lang="ts">
  import { dev } from '$app/environment';
  import { afterNavigate, goto } from '$app/navigation';
  import { onMount } from 'svelte';

  import { fetchAuthStatus, fetchProfile } from '$lib/api/client';
  import PwaUpdateBanner from '$lib/components/PwaUpdateBanner.svelte';
  import '../app.css';

  let { children } = $props();
  let ready = $state(false);
  let updateReady = $state(false);
  let updateReloading = $state(false);
  let updateRegistration: ServiceWorkerRegistration | null = null;

  function applyUpdate() {
    if (updateReloading) return;
    updateReloading = true;
    const waiting = updateRegistration?.waiting;
    if (waiting) {
      waiting.postMessage({ type: 'SKIP_WAITING' });
      window.setTimeout(() => window.location.reload(), 1500);
    } else {
      window.location.reload();
    }
  }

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
      const hadController = Boolean(navigator.serviceWorker.controller);
      const markUpdate = () => {
        if (hadController) updateReady = true;
      };
      const onControllerChange = () => {
        if (updateReloading) {
          window.location.reload();
          return;
        }
        markUpdate();
      };
      const checkForUpdate = () => {
        if (document.visibilityState !== 'visible') return;
        void updateRegistration?.update();
      };

      navigator.serviceWorker.addEventListener(
        'controllerchange',
        onControllerChange
      );
      document.addEventListener('visibilitychange', checkForUpdate);
      window.addEventListener('focus', checkForUpdate);
      const updateTimer = window.setInterval(checkForUpdate, 5 * 60_000);

      navigator.serviceWorker
        .register('/sw.js', { updateViaCache: 'none' })
        .then((registration) => {
          updateRegistration = registration;
          if (registration.waiting) markUpdate();
          registration.addEventListener('updatefound', () => {
            const worker = registration.installing;
            if (!worker) return;
            worker.addEventListener('statechange', () => {
              if (worker.state === 'installed' && navigator.serviceWorker.controller) {
                markUpdate();
              }
            });
          });
          void registration.update();
        })
        .catch((error) => {
          console.warn('No se pudo registrar el service worker', error);
        });

      return () => {
        navigator.serviceWorker.removeEventListener(
          'controllerchange',
          onControllerChange
        );
        document.removeEventListener('visibilitychange', checkForUpdate);
        window.removeEventListener('focus', checkForUpdate);
        window.clearInterval(updateTimer);
      };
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

<PwaUpdateBanner
  visible={updateReady}
  reloading={updateReloading}
  onUpdate={applyUpdate}
/>
