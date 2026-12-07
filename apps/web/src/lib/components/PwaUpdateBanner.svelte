<script lang="ts">
  let {
    visible,
    reloading = false,
    onUpdate
  }: {
    visible: boolean;
    reloading?: boolean;
    onUpdate: () => void;
  } = $props();
</script>

{#if visible}
  <div
    aria-label="Actualización de la aplicación"
    class="fixed inset-x-3 bottom-4 z-50 mx-auto flex max-w-xl flex-col gap-3 rounded-2xl border border-stone-200 bg-white px-4 py-3 text-sm shadow-xl sm:flex-row sm:items-center sm:justify-between"
  >
    <p role="status" aria-live="polite" class="text-stone-800">
      Nueva versión disponible. Actualiza para cargar los últimos cambios.
    </p>
    <button
      type="button"
      onclick={onUpdate}
      disabled={reloading}
      class="shrink-0 rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600 disabled:opacity-50"
    >
      {reloading ? 'Actualizando…' : 'Actualizar'}
    </button>
  </div>
{/if}
