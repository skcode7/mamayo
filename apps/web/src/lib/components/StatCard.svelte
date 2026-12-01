<script lang="ts">
  let {
    label,
    value,
    hint = '',
    tone = 'default',
    badge = ''
  }: {
    label: string;
    value: string;
    hint?: string;
    tone?: 'default' | 'danger';
    badge?: string;
  } = $props();
</script>

<article class="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
  <p class="text-xs font-medium uppercase tracking-wide text-stone-500">
    {label}
  </p>
  <div class="mt-2 flex items-baseline gap-2">
    <p
      class="tabular text-2xl font-semibold {tone === 'danger'
        ? 'text-red-700'
        : 'text-stone-900'}"
    >
      {value}
    </p>
    {#if badge}
      <span
        class="rounded-full px-2 py-0.5 text-xs font-semibold {tone === 'danger'
          ? 'bg-red-100 text-red-700'
          : 'bg-stone-100 text-stone-600'}"
      >
        {badge}
      </span>
    {/if}
  </div>
  {#if hint}
    <p class="mt-1 text-sm text-stone-500">{hint}</p>
  {/if}
</article>
