<script lang="ts">
  let dialog = $state<HTMLDialogElement | null>(null);
  let title = $state('');
  let description = $state('');

  const MESSAGES = {
    notes: {
      title: 'Grabar notas',
      description:
        'La grabación de notas con audio llega en un próximo cambio. Todavía no se graba nada ni se envía información.'
    },
    planning: {
      title: 'Planificación con IA',
      description:
        'El modo de planificación con IA llega en un próximo cambio. Todavía no se inicia ninguna sesión ni se consulta un proveedor de IA.'
    }
  } as const;

  function open(kind: keyof typeof MESSAGES) {
    title = MESSAGES[kind].title;
    description = MESSAGES[kind].description;
    dialog?.showModal();
  }

  function close() {
    dialog?.close();
  }

  function closeOnBackdrop(event: MouseEvent) {
    if (event.target === dialog) close();
  }
</script>

<div class="fixed right-4 bottom-5 z-40 flex flex-col gap-3">
  <button
    type="button"
    onclick={() => open('planning')}
    aria-label="Entrar a planificación con IA"
    title="Planificación con IA"
    class="flex h-12 w-12 items-center justify-center rounded-full border border-stone-200 bg-white text-stone-700 shadow-lg transition hover:bg-stone-50"
  >
    <svg
      aria-hidden="true"
      viewBox="0 0 24 24"
      class="h-5 w-5"
      fill="none"
      stroke="currentColor"
      stroke-width="1.8"
      stroke-linecap="round"
      stroke-linejoin="round"
    >
      <path d="M12 3v3M12 18v3M4.2 7.2l2.1 2.1M17.7 14.7l2.1 2.1M3 12h3M18 12h3M4.2 16.8l2.1-2.1M17.7 9.3l2.1-2.1" />
      <circle cx="12" cy="12" r="3" />
    </svg>
  </button>
  <button
    type="button"
    onclick={() => open('notes')}
    aria-label="Grabar notas"
    title="Grabar notas"
    class="flex h-14 w-14 items-center justify-center rounded-full bg-orange-600 text-white shadow-lg transition hover:bg-orange-700"
  >
    <svg
      aria-hidden="true"
      viewBox="0 0 24 24"
      class="h-6 w-6"
      fill="none"
      stroke="currentColor"
      stroke-width="1.8"
      stroke-linecap="round"
      stroke-linejoin="round"
    >
      <rect x="9" y="3" width="6" height="11" rx="3" />
      <path d="M5 11a7 7 0 0 0 14 0M12 18v3M9 21h6" />
    </svg>
  </button>
</div>

<dialog
  bind:this={dialog}
  onclick={closeOnBackdrop}
  class="m-auto w-[min(92vw,28rem)] rounded-2xl border border-stone-200 bg-white p-0 shadow-xl backdrop:bg-stone-900/40"
  aria-labelledby="coming-soon-title"
>
  <div class="p-5">
    <p
      class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600"
    >
      Próximamente
    </p>
    <h2 id="coming-soon-title" class="mt-1 text-lg font-semibold text-stone-900">
      {title}
    </h2>
    <p class="mt-2 text-sm text-stone-600">{description}</p>
    <div class="mt-5 flex justify-end">
      <button
        type="button"
        onclick={close}
        class="rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800"
      >
        Cerrar
      </button>
    </div>
  </div>
</dialog>
