<script lang="ts">
  import { dev } from '$app/environment';
  import { onMount } from 'svelte';

  import '../app.css';

  let { children } = $props();

  onMount(() => {
    if (dev || !('serviceWorker' in navigator)) return;
    navigator.serviceWorker.register('/sw.js').catch((error) => {
      console.warn('No se pudo registrar el service worker', error);
    });
  });
</script>

{@render children()}
