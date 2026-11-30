<script lang="ts">
  import type { Snippet } from 'svelte';

  let {
    title,
    subtitle = '',
    children
  }: { title: string; subtitle?: string; children: Snippet } = $props();
</script>

<section
  class="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm"
  aria-label={title}
>
  <header class="mb-4">
    <h2 class="text-base font-semibold text-stone-900">{title}</h2>
    {#if subtitle}
      <p class="mt-1 text-sm text-stone-500">{subtitle}</p>
    {/if}
  </header>
  {@render children()}
</section>
