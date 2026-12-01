<script lang="ts">
  import type { Snippet } from 'svelte';

  let {
    title,
    subtitle = '',
    actionLabel = '',
    actionHref = '',
    external = false,
    children
  }: {
    title: string;
    subtitle?: string;
    actionLabel?: string;
    actionHref?: string;
    external?: boolean;
    children: Snippet;
  } = $props();
</script>

<section
  class="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm"
  aria-label={title}
>
  <header class="mb-4 flex items-start justify-between gap-3">
    <div class="min-w-0">
      <h2 class="text-base font-semibold text-stone-900">{title}</h2>
      {#if subtitle}
        <p class="mt-1 text-sm text-stone-500">{subtitle}</p>
      {/if}
    </div>
    {#if actionLabel && actionHref}
      <a
        href={actionHref}
        target={external ? '_blank' : undefined}
        rel={external ? 'noopener noreferrer' : undefined}
        aria-label="{actionLabel} {title}"
        class="shrink-0 text-sm font-medium text-orange-700 hover:text-orange-800"
      >
        {actionLabel}
      </a>
    {/if}
  </header>
  {@render children()}
</section>
