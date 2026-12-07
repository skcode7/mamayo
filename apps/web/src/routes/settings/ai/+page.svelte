<script lang="ts">
  import { onMount } from 'svelte';

  import {
    ApiError,
    createAIModel,
    deleteAIModel,
    fetchAIModels,
    updateAIModel,
    type AIModel
  } from '$lib/api/client';

  const USE_TYPES: { id: string; label: string }[] = [
    { id: 'activity_analysis', label: 'Análisis de actividades' },
    { id: 'workout_generation', label: 'Generación de workouts' },
    { id: 'plan_generation', label: 'Generación de planes' },
    { id: 'history_analysis', label: 'Análisis del historial' },
    { id: 'capture_interpretation', label: 'Interpretación de capturas' }
  ];
  const DEFAULT_BASE_URL = 'https://openrouter.ai/api/v1';
  const REASONING_OPTIONS = [
    { value: 'none', label: 'Ninguno' },
    { value: 'low', label: 'Bajo' },
    { value: 'medium', label: 'Medio' },
    { value: 'high', label: 'Alto' }
  ];

  type Form = {
    provider: string;
    model: string;
    use_type: string;
    display_name: string;
    base_url: string;
    enabled: boolean;
    is_default: boolean;
    temperature: string;
    max_tokens: string;
    reasoning: string;
    prompt_append: string;
  };

  let models = $state<AIModel[]>([]);
  let loading = $state(true);
  let error = $state<string | null>(null);
  let notice = $state<string | null>(null);
  let busyId = $state<number | null>(null);
  let confirmingId = $state<number | null>(null);

  let dialog = $state<HTMLDialogElement | null>(null);
  let editing = $state<AIModel | null>(null);
  let form = $state<Form>(emptyForm('activity_analysis'));
  let formError = $state<string | null>(null);
  let saving = $state(false);

  let groups = $derived(
    USE_TYPES.map((type) => ({
      ...type,
      rows: models.filter((row) => row.use_type === type.id)
    }))
  );
  let reasoningChoices = $derived(
    REASONING_OPTIONS.some((option) => option.value === form.reasoning)
      ? REASONING_OPTIONS
      : [
          ...REASONING_OPTIONS,
          { value: form.reasoning, label: `Actual (${form.reasoning})` }
        ]
  );

  function emptyForm(useType: string): Form {
    return {
      provider: 'openrouter',
      model: '',
      use_type: useType,
      display_name: '',
      base_url: DEFAULT_BASE_URL,
      enabled: true,
      is_default: false,
      temperature: '',
      max_tokens: '',
      reasoning: 'low',
      prompt_append: ''
    };
  }

  function messageFor(cause: unknown): string {
    return cause instanceof ApiError
      ? cause.message
      : 'No se pudo conectar con la API.';
  }

  function useTypeLabel(id: string): string {
    return USE_TYPES.find((type) => type.id === id)?.label ?? id;
  }

  function numberOrNull(value: string): number | null {
    const parsed = Number(value.replace(',', '.'));
    return value.trim() && Number.isFinite(parsed) ? parsed : null;
  }

  function settingText(
    settings: AIModel['settings'],
    key: 'temperature' | 'max_tokens'
  ): string {
    const value = settings?.[key];
    return typeof value === 'number' ? String(value) : '';
  }

  function effortOf(settings: AIModel['settings']): string {
    const reasoning = settings?.reasoning;
    if (
      reasoning &&
      typeof reasoning === 'object' &&
      'effort' in reasoning &&
      typeof reasoning.effort === 'string'
    ) {
      return reasoning.effort;
    }
    return 'low';
  }

  function buildSettings(): Record<string, unknown> {
    const settings: Record<string, unknown> = { ...(editing?.settings ?? {}) };
    const temperature = numberOrNull(form.temperature);
    const maxTokens = numberOrNull(form.max_tokens);
    if (temperature == null) delete settings.temperature;
    else settings.temperature = temperature;
    if (maxTokens == null) delete settings.max_tokens;
    else settings.max_tokens = Math.round(maxTokens);
    settings.reasoning = { effort: form.reasoning };
    return settings;
  }

  function validate(): string | null {
    if (!editing) {
      if (!form.provider.trim()) return 'Indica el proveedor.';
      if (!form.model.trim()) return 'Indica el modelo.';
    }
    if (!form.display_name.trim()) return 'Indica un nombre para mostrar.';
    if (form.temperature.trim()) {
      const value = numberOrNull(form.temperature);
      if (value == null || value < 0 || value > 2) {
        return 'La temperatura debe estar entre 0 y 2.';
      }
    }
    if (form.max_tokens.trim()) {
      const value = numberOrNull(form.max_tokens);
      if (value == null || value < 1 || !Number.isInteger(value)) {
        return 'Los tokens máximos deben ser un entero mayor que cero.';
      }
    }
    if (form.prompt_append.length > 4000) {
      return 'La instrucción adicional no puede superar 4000 caracteres.';
    }
    return null;
  }

  async function reload() {
    models = await fetchAIModels();
  }

  async function load() {
    loading = true;
    error = null;
    try {
      await reload();
    } catch (cause) {
      error = messageFor(cause);
    } finally {
      loading = false;
    }
  }

  async function runRowAction(
    row: AIModel,
    action: () => Promise<unknown>,
    success: string
  ) {
    if (busyId !== null) return;
    busyId = row.id;
    error = null;
    notice = null;
    try {
      await action();
      notice = success;
      confirmingId = null;
      await reload();
    } catch (cause) {
      error = messageFor(cause);
    } finally {
      busyId = null;
    }
  }

  function toggleEnabled(row: AIModel) {
    void runRowAction(
      row,
      () => updateAIModel(row.id, { enabled: !row.enabled }),
      row.enabled ? 'Modelo deshabilitado.' : 'Modelo habilitado.'
    );
  }

  function markDefault(row: AIModel) {
    void runRowAction(
      row,
      () => updateAIModel(row.id, { is_default: true }),
      `${row.display_name} es ahora el default de ${useTypeLabel(row.use_type)}.`
    );
  }

  function removeModel(row: AIModel) {
    void runRowAction(
      row,
      () => deleteAIModel(row.id),
      row.is_default
        ? `Eliminaste el default de ${useTypeLabel(row.use_type)}. Configura otro para usarlo.`
        : 'Modelo eliminado.'
    );
  }

  function openCreate(useType: string) {
    editing = null;
    formError = null;
    form = emptyForm(useType);
    dialog?.showModal();
  }

  function openEdit(row: AIModel) {
    editing = row;
    formError = null;
    form = {
      provider: row.provider,
      model: row.model,
      use_type: row.use_type,
      display_name: row.display_name,
      base_url: row.base_url ?? '',
      enabled: row.enabled,
      is_default: row.is_default,
      temperature: settingText(row.settings, 'temperature'),
      max_tokens: settingText(row.settings, 'max_tokens'),
      reasoning: effortOf(row.settings),
      prompt_append: row.prompt_append ?? ''
    };
    dialog?.showModal();
  }

  function closeDialog() {
    dialog?.close();
  }

  async function save() {
    if (saving) return;
    const problem = validate();
    if (problem) {
      formError = problem;
      return;
    }
    saving = true;
    formError = null;
    notice = null;
    const shared = {
      display_name: form.display_name.trim(),
      base_url: form.base_url.trim() || null,
      enabled: form.enabled,
      is_default: form.is_default,
      settings: buildSettings(),
      prompt_append: form.prompt_append.trim() || null
    };
    try {
      if (editing) {
        await updateAIModel(editing.id, shared);
        notice = 'Modelo actualizado.';
      } else {
        await createAIModel({
          ...shared,
          provider: form.provider.trim(),
          model: form.model.trim(),
          use_type: form.use_type
        });
        notice = 'Modelo creado.';
      }
      closeDialog();
      await reload();
    } catch (cause) {
      formError = messageFor(cause);
    } finally {
      saving = false;
    }
  }

  onMount(() => {
    void load();
  });
</script>

<svelte:head>
  <title>Mamayo · Ajustes de IA</title>
</svelte:head>

<div class="mx-auto min-h-screen max-w-4xl px-4 py-8">
  <div class="flex flex-wrap items-start justify-between gap-3">
    <div>
      <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
        Mamayo
      </p>
      <h1 class="mt-1 text-2xl font-semibold tracking-tight text-stone-900">
        Ajustes de IA
      </h1>
      <p class="mt-1 text-sm text-stone-500">
        Modelos por tipo de uso. La clave de API se toma del servidor y no se
        muestra aquí.
      </p>
    </div>
    <div class="flex shrink-0 flex-wrap items-center gap-2">
      <button
        type="button"
        onclick={() => openCreate('activity_analysis')}
        class="min-h-10 rounded-xl bg-stone-900 px-3 py-2 text-xs font-medium text-white transition hover:bg-stone-800 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600 sm:text-sm"
      >
        Agregar modelo
      </button>
      <a
        href="/"
        class="text-sm font-medium text-orange-700 hover:text-orange-800 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600"
      >
        ← Volver a inicio
      </a>
    </div>
  </div>

  {#if error}
    <div
      role="alert"
      class="mt-4 flex flex-wrap items-center justify-between gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-900"
    >
      <p>{error}</p>
      {#if !models.length && !loading}
        <button
          type="button"
          onclick={() => void load()}
          class="rounded-lg border border-red-300 bg-white px-3 py-1.5 text-xs font-medium text-red-900 hover:bg-red-100"
        >
          Reintentar
        </button>
      {/if}
    </div>
  {/if}

  {#if notice}
    <p
      role="status"
      class="mt-4 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-900"
    >
      {notice}
    </p>
  {/if}

  {#if loading}
    <p class="mt-6 text-sm text-stone-500">Cargando modelos de IA…</p>
  {:else}
    <div class="mt-6 grid gap-6">
      {#each groups as group (group.id)}
        {@const defaultRow = group.rows.find((row) => row.is_default && row.enabled)}
        <section
          aria-labelledby={`group-${group.id}`}
          class="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm"
        >
          <div class="flex flex-wrap items-start justify-between gap-3">
            <div class="min-w-0">
              <h2 id={`group-${group.id}`} class="text-base font-semibold text-stone-900">
                {group.label}
              </h2>
              {#if defaultRow}
                <p class="mt-1 text-sm text-stone-500">
                  Default: <span class="text-stone-800">{defaultRow.display_name}</span>
                </p>
              {:else if group.rows.length}
                <p class="mt-1 text-sm text-amber-800">
                  Sin default activo. Los procesos que lo necesitan mostrarán un error.
                </p>
              {/if}
            </div>
          </div>

          {#if group.rows.length === 0}
            <p class="mt-4 rounded-xl bg-stone-50 px-4 py-4 text-center text-sm text-stone-500">
              Sin configuraciones. Agrega un modelo para que este proceso funcione.
            </p>
          {:else}
            <ul class="mt-4 grid gap-3 md:grid-cols-2">
              {#each group.rows as row (row.id)}
                <li class="rounded-xl border border-stone-200 p-4">
                  <div class="flex flex-wrap items-start justify-between gap-2">
                    <div class="min-w-0">
                      <h3 class="truncate text-sm font-semibold text-stone-900">
                        {row.display_name}
                      </h3>
                      <p class="mt-0.5 truncate text-xs text-stone-500">
                        {row.provider} · {row.model}
                      </p>
                    </div>
                    <div class="flex flex-wrap gap-1.5">
                      {#if row.is_default}
                        <span class="rounded-full bg-emerald-100 px-2 py-0.5 text-[11px] font-medium text-emerald-800">
                          Default
                        </span>
                      {/if}
                      <span
                        class="rounded-full px-2 py-0.5 text-[11px] font-medium {row.enabled
                          ? 'bg-stone-100 text-stone-700'
                          : 'bg-amber-100 text-amber-900'}"
                      >
                        {row.enabled ? 'Habilitado' : 'Deshabilitado'}
                      </span>
                    </div>
                  </div>

                  <dl class="mt-3 grid grid-cols-3 gap-2 text-xs">
                    <div>
                      <dt class="text-stone-500">Razonamiento</dt>
                      <dd class="font-medium text-stone-800">{effortOf(row.settings)}</dd>
                    </div>
                    <div>
                      <dt class="text-stone-500">Temperatura</dt>
                      <dd class="tabular font-medium text-stone-800">
                        {settingText(row.settings, 'temperature') || '—'}
                      </dd>
                    </div>
                    <div>
                      <dt class="text-stone-500">Máx. tokens</dt>
                      <dd class="tabular font-medium text-stone-800">
                        {settingText(row.settings, 'max_tokens') || '—'}
                      </dd>
                    </div>
                  </dl>
                  {#if row.prompt_append}
                    <p class="mt-2 line-clamp-2 text-xs text-stone-500">
                      Instrucción adicional: {row.prompt_append}
                    </p>
                  {/if}

                  <div class="mt-3 flex flex-wrap gap-2">
                    <button
                      type="button"
                      onclick={() => openEdit(row)}
                      disabled={busyId !== null}
                      class="rounded-lg border border-stone-300 bg-white px-2.5 py-1.5 text-xs font-medium text-stone-700 transition hover:bg-stone-50 disabled:opacity-50"
                    >
                      Editar
                    </button>
                    {#if row.enabled && !row.is_default}
                      <button
                        type="button"
                        onclick={() => markDefault(row)}
                        disabled={busyId !== null}
                        class="rounded-lg border border-stone-300 bg-white px-2.5 py-1.5 text-xs font-medium text-stone-700 transition hover:bg-stone-50 disabled:opacity-50"
                      >
                        {busyId === row.id ? 'Guardando…' : 'Marcar como default'}
                      </button>
                    {/if}
                    <button
                      type="button"
                      onclick={() => toggleEnabled(row)}
                      disabled={busyId !== null}
                      class="rounded-lg border border-stone-300 bg-white px-2.5 py-1.5 text-xs font-medium text-stone-700 transition hover:bg-stone-50 disabled:opacity-50"
                    >
                      {row.enabled ? 'Deshabilitar' : 'Habilitar'}
                    </button>
                    <button
                      type="button"
                      onclick={() => (confirmingId = row.id)}
                      disabled={busyId !== null}
                      class="rounded-lg px-2.5 py-1.5 text-xs font-medium text-red-700 transition hover:bg-red-50 disabled:opacity-50"
                    >
                      Eliminar
                    </button>
                  </div>

                  {#if confirmingId === row.id}
                    <div class="mt-3 rounded-lg border border-red-200 bg-red-50 p-3">
                      <p class="text-xs text-red-900">
                        ¿Eliminar {row.display_name}?
                        {#if row.is_default}
                          Es el default de este tipo de uso y quedará sin default.
                        {/if}
                      </p>
                      <div class="mt-2 flex flex-wrap gap-2">
                        <button
                          type="button"
                          onclick={() => removeModel(row)}
                          disabled={busyId !== null}
                          class="rounded-lg bg-red-700 px-2.5 py-1.5 text-xs font-medium text-white transition hover:bg-red-800 disabled:opacity-50"
                        >
                          {busyId === row.id ? 'Eliminando…' : 'Sí, eliminar'}
                        </button>
                        <button
                          type="button"
                          onclick={() => (confirmingId = null)}
                          disabled={busyId !== null}
                          class="rounded-lg px-2.5 py-1.5 text-xs font-medium text-stone-600 hover:text-stone-900 disabled:opacity-50"
                        >
                          Cancelar
                        </button>
                      </div>
                    </div>
                  {/if}
                </li>
              {/each}
            </ul>
          {/if}
        </section>
      {/each}
    </div>
  {/if}
</div>

<dialog
  bind:this={dialog}
  aria-labelledby="ai-dialog-title"
  class="m-auto max-h-[90vh] w-[min(92vw,36rem)] overflow-y-auto rounded-2xl border border-stone-200 bg-white p-0 text-stone-900 shadow-xl backdrop:bg-stone-900/40"
>
  <form
    class="p-5"
    onsubmit={(event) => {
      event.preventDefault();
      void save();
    }}
  >
    <div class="flex items-start justify-between gap-3">
      <div>
        <h2 id="ai-dialog-title" class="text-base font-semibold text-stone-900">
          {editing ? 'Editar modelo' : 'Nuevo modelo'}
        </h2>
        <p class="text-sm text-stone-500">
          {editing
            ? 'Proveedor, modelo y tipo de uso no se editan; crea otra configuración para cambiarlos.'
            : 'La clave de API no se ingresa aquí.'}
        </p>
      </div>
      <button
        type="button"
        onclick={closeDialog}
        aria-label="Cerrar"
        class="rounded-lg p-1 text-stone-400 transition hover:text-stone-700 focus-visible:outline focus-visible:outline-2 focus-visible:outline-orange-600"
      >
        <svg
          aria-hidden="true"
          viewBox="0 0 24 24"
          class="h-5 w-5"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
        >
          <path d="M6 6l12 12M18 6L6 18" />
        </svg>
      </button>
    </div>

    <div class="mt-4 grid gap-3 sm:grid-cols-2">
      <label class="block text-sm font-medium text-stone-700">
        Tipo de uso
        <select
          bind:value={form.use_type}
          disabled={editing !== null}
          class="mt-1 w-full rounded-xl border border-stone-300 bg-white px-3 py-2 text-stone-900 outline-none focus:border-orange-500 disabled:bg-stone-100 disabled:text-stone-500"
        >
          {#each USE_TYPES as type (type.id)}
            <option value={type.id}>{type.label}</option>
          {/each}
        </select>
      </label>
      <label class="block text-sm font-medium text-stone-700">
        Proveedor
        <input
          bind:value={form.provider}
          disabled={editing !== null}
          autocomplete="off"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500 disabled:bg-stone-100 disabled:text-stone-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700 sm:col-span-2">
        Modelo
        <input
          bind:value={form.model}
          disabled={editing !== null}
          autocomplete="off"
          placeholder="google/gemini-3.7-flash"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500 disabled:bg-stone-100 disabled:text-stone-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700">
        Nombre para mostrar
        <input
          bind:value={form.display_name}
          maxlength="128"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700">
        URL base
        <input
          bind:value={form.base_url}
          maxlength="255"
          inputmode="url"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700">
        Temperatura (0–2)
        <input
          bind:value={form.temperature}
          inputmode="decimal"
          placeholder="Por defecto"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700">
        Máximo de tokens
        <input
          bind:value={form.max_tokens}
          inputmode="numeric"
          placeholder="Por defecto"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700">
        Razonamiento
        <select
          bind:value={form.reasoning}
          class="mt-1 w-full rounded-xl border border-stone-300 bg-white px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        >
          {#each reasoningChoices as option (option.value)}
            <option value={option.value}>{option.label}</option>
          {/each}
        </select>
      </label>
      <div class="block text-sm font-medium text-stone-700 sm:col-span-2">
        <label for="ai-prompt-append">Instrucción adicional</label>
        <textarea
          id="ai-prompt-append"
          bind:value={form.prompt_append}
          maxlength="4000"
          rows="3"
          aria-describedby="ai-prompt-append-hint"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        ></textarea>
        <span id="ai-prompt-append-hint" class="mt-1 block text-xs font-normal text-stone-500">
          Se agrega al prompt de este tipo de uso. Para workouts, usa razonamiento bajo o medio.
        </span>
      </div>
    </div>

    <div class="mt-4 flex flex-wrap gap-4">
      <label class="flex items-center gap-2 text-sm text-stone-700">
        <input type="checkbox" bind:checked={form.enabled} class="h-4 w-4 accent-stone-900" />
        Habilitado
      </label>
      <label class="flex items-center gap-2 text-sm text-stone-700">
        <input type="checkbox" bind:checked={form.is_default} class="h-4 w-4 accent-stone-900" />
        Usar como default
      </label>
    </div>

    <div class="sticky bottom-0 -mx-5 -mb-5 mt-5 border-t border-stone-100 bg-white px-5 py-4">
      {#if formError}
        <p role="alert" class="mb-3 rounded-xl border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-900">
          {formError}
        </p>
      {/if}
      <div class="flex justify-end gap-2">
        <button
          type="button"
          onclick={closeDialog}
          class="rounded-xl px-3 py-2 text-sm font-medium text-stone-600 transition hover:text-stone-900"
        >
          Cancelar
        </button>
        <button
          type="submit"
          disabled={saving}
          class="rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800 disabled:opacity-50"
        >
          {saving ? 'Guardando…' : editing ? 'Guardar cambios' : 'Crear modelo'}
        </button>
      </div>
    </div>
  </form>
</dialog>
