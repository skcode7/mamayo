<script lang="ts">
  let {
    label,
    value,
    hint = ''
  }: { label: string; value: string; hint?: string } = $props();
</script>

<article class="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
  <p class="text-xs font-medium uppercase tracking-wide text-stone-500">
    {label}
  </p>
  <p class="tabular mt-2 text-2xl font-semibold text-stone-900">{value}</p>
  {#if hint}
    <p class="mt-1 text-sm text-stone-500">{hint}</p>
  {/if}
</article>
