<script lang="ts">
  import { onMount } from 'svelte';

  import {
    ApiError,
    createNote,
    deleteActivity,
    deleteNote,
    fetchActivities,
    fetchLatestAnalysis,
    fetchNotes,
    generateAnalysis,
    updateActivity,
    updateNote,
    type Activity,
    type ActivityAnalysis,
    type ActivityNote,
    type ActivityUpdate,
    type SyncResult
  } from '$lib/api/client';
  import SyncButton from '$lib/components/SyncButton.svelte';
  import {
    formatDate,
    formatDateTime,
    formatDistance,
    formatDuration,
    formatHeartRate,
    formatPace
  } from '$lib/format';

  const PAGE_SIZE = 20;

  let items = $state<Activity[]>([]);
  let total = $state(0);
  let offset = $state(0);
  let loading = $state(true);
  let loadingMore = $state(false);
  let error = $state<string | null>(null);
  let pageError = $state<string | null>(null);
  let syncNotice = $state<{
    tone: 'success' | 'error';
    text: string;
  } | null>(null);
  let sentinel = $state<HTMLDivElement | null>(null);
  let inFlight = false;

  let notesDialog = $state<HTMLDialogElement | null>(null);
  let analysisDialog = $state<HTMLDialogElement | null>(null);
  let notesActivity = $state<Activity | null>(null);
  let notes = $state<ActivityNote[]>([]);
  let notesLoading = $state(false);
  let notesError = $state<string | null>(null);
  let noteContent = $state('');
  let editingNoteId = $state<number | null>(null);
  let savingNote = $state(false);
  let analysisActivity = $state<Activity | null>(null);
  let analysis = $state<ActivityAnalysis | null>(null);
  let analysisLoading = $state(false);
  let analysisRunning = $state(false);
  let analysisError = $state<string | null>(null);

  let editDialog = $state<HTMLDialogElement | null>(null);
  let deleteDialog = $state<HTMLDialogElement | null>(null);
  let editing = $state<Activity | null>(null);
  let editSport = $state('');
  let editLocation = $state('');
  let editStartedAt = $state('');
  let editDistanceKm = $state('');
  let editDurationMin = $state('');
  let editAvgHr = $state('');
  let editCalories = $state('');
  let editSets = $state('');
  let editError = $state<string | null>(null);
  let savingEdit = $state(false);
  let deleteTarget = $state<Activity | null>(null);
  let deleteError = $state<string | null>(null);
  let deleting = $state(false);

  let hasMore = $derived(offset < total);

  async function loadPage(reset = false) {
    if (inFlight) return;
    if (!reset && !hasMore) return;

    inFlight = true;
    if (reset) {
      loading = true;
      error = null;
    } else {
      loadingMore = true;
      pageError = null;
    }

    try {
      const page = await fetchActivities(PAGE_SIZE, reset ? 0 : offset);
      const seen = new Set(items.map((item) => item.id));
      const incoming = reset
        ? page.items
        : page.items.filter((item) => !seen.has(item.id));
      items = reset ? incoming : [...items, ...incoming];
      total = page.total;
      offset = page.offset + page.items.length;
    } catch (cause) {
      const message =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo conectar con la API.';
      if (reset) {
        error = message;
      } else {
        pageError = message;
      }
    } finally {
      inFlight = false;
      if (reset) {
        loading = false;
      } else {
        loadingMore = false;
      }
    }
  }

  function loadMore() {
    void loadPage(false);
  }

  function retry() {
    void loadPage(true);
  }

  function startSync() {
    syncNotice = null;
  }

  function formatSyncResult(result: SyncResult): string {
    if (result.found === 0) {
      return 'COROS no devolvió actividades en los últimos 7 días.';
    }

    const created =
      result.created === 0
        ? 'Sin actividades nuevas'
        : `${result.created} ${result.created === 1 ? 'nueva' : 'nuevas'}`;
    const updated = `${result.updated} ${
      result.updated === 1 ? 'actualizada' : 'actualizadas'
    }`;
    const fit =
      result.files_downloaded > 0
        ? `; ${result.files_downloaded} FIT ${
            result.files_downloaded === 1 ? 'descargado' : 'descargados'
          }`
        : '';
    const warning = result.warnings?.[0]
      ? ` ${result.warnings[0]}${
          result.warnings.length > 1
            ? ` (+${result.warnings.length - 1} aviso${
                result.warnings.length - 1 === 1 ? '' : 's'
              })`
            : ''
        }`
      : '';

    return `${created}; ${updated}${fit}.${warning}`;
  }

  function handleSynced(result: SyncResult) {
    syncNotice = { tone: 'success', text: formatSyncResult(result) };
    void loadPage(true);
  }

  function handleSyncError(message: string) {
    syncNotice = { tone: 'error', text: message };
  }

  async function loadNotes(activityId: number) {
    notesLoading = true;
    notesError = null;
    try {
      const page = await fetchNotes(activityId);
      notes = page.items;
    } catch (cause) {
      notesError =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudieron cargar las notas.';
    } finally {
      notesLoading = false;
    }
  }

  async function openNotes(activity: Activity) {
    notesActivity = activity;
    notes = [];
    notesError = null;
    noteContent = '';
    editingNoteId = null;
    analysis = null;
    notesDialog?.showModal();
    await loadNotes(activity.id);
  }

  function closeNotes() {
    notesDialog?.close();
  }

  function startEditNote(note: ActivityNote) {
    editingNoteId = note.id;
    noteContent = note.content;
    notesError = null;
  }

  function cancelNoteEdit() {
    editingNoteId = null;
    noteContent = '';
    notesError = null;
  }

  async function saveNote() {
    if (!notesActivity) return;
    const content = noteContent.trim();
    if (!content) {
      notesError = 'La nota no puede estar vacía.';
      return;
    }
    savingNote = true;
    notesError = null;
    try {
      if (editingNoteId !== null) {
        await updateNote(notesActivity.id, editingNoteId, content);
      } else {
        await createNote(notesActivity.id, content);
      }
      await loadNotes(notesActivity.id);
      editingNoteId = null;
      noteContent = '';
    } catch (cause) {
      notesError =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo guardar la nota. Intenta de nuevo.';
    } finally {
      savingNote = false;
    }
  }

  async function removeNote(note: ActivityNote) {
    if (!notesActivity) return;
    if (!window.confirm('¿Eliminar esta nota?')) return;
    notesError = null;
    try {
      await deleteNote(notesActivity.id, note.id);
      await loadNotes(notesActivity.id);
    } catch (cause) {
      notesError =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo eliminar la nota. Intenta de nuevo.';
    }
  }

  async function openAnalysis(activity: Activity) {
    analysisActivity = activity;
    analysis = null;
    analysisError = null;
    analysisLoading = true;
    analysisDialog?.showModal();
    try {
      analysis = await fetchLatestAnalysis(activity.id);
    } catch (cause) {
      analysisError =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo cargar el análisis.';
    } finally {
      analysisLoading = false;
    }
  }

  async function runAnalysis() {
    if (!analysisActivity) return;
    analysisRunning = true;
    analysisError = null;
    try {
      analysis = await generateAnalysis(analysisActivity.id);
    } catch (cause) {
      analysisError =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo generar el análisis. Intenta de nuevo.';
    } finally {
      analysisRunning = false;
    }
  }

  function closeAnalysis() {
    analysisDialog?.close();
  }

  function toDateTimeLocal(value: string | null): string {
    if (!value) return '';
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return '';
    const local = new Date(
      date.getTime() - date.getTimezoneOffset() * 60000
    );
    return local.toISOString().slice(0, 16);
  }

  function openEdit(activity: Activity) {
    editing = activity;
    editSport = activity.sport_name;
    editLocation = activity.location ?? '';
    editStartedAt = toDateTimeLocal(activity.started_at);
    editDistanceKm = activity.distance_meters
      ? String(activity.distance_meters / 1000)
      : '';
    editDurationMin = activity.duration_seconds
      ? String(Math.round(activity.duration_seconds / 60))
      : '';
    editAvgHr = activity.avg_hr === null ? '' : String(activity.avg_hr);
    editCalories = activity.calories === null ? '' : String(activity.calories);
    editSets = activity.sets === null ? '' : String(activity.sets);
    editError = null;
    editDialog?.showModal();
  }

  function closeEdit() {
    editDialog?.close();
  }

  async function saveEdit() {
    if (!editing) return;
    const sport = editSport.trim();
    if (!sport) {
      editError = 'El deporte es obligatorio.';
      return;
    }

    const distanceValue = editDistanceKm.trim();
    const durationValue = editDurationMin.trim();
    const hrValue = editAvgHr.trim();
    const caloriesValue = editCalories.trim();
    const setsValue = editSets.trim();

    let distance: number | null = null;
    let duration: number | null = null;
    let hr: number | null = null;
    let calories: number | null = null;
    let sets: number | null = null;

    if (distanceValue) {
      const parsed = Number(distanceValue.replace(',', '.'));
      if (!Number.isFinite(parsed) || parsed < 0) {
        editError = 'La distancia debe ser un número mayor o igual a cero.';
        return;
      }
      distance = Math.round(parsed * 1000);
    }
    if (durationValue) {
      const parsed = Number(durationValue.replace(',', '.'));
      if (!Number.isFinite(parsed) || parsed < 0) {
        editError = 'La duración debe ser un número mayor o igual a cero.';
        return;
      }
      duration = Math.round(parsed * 60);
    }
    if (hrValue) {
      const parsed = Number(hrValue);
      if (!Number.isFinite(parsed) || parsed < 0) {
        editError = 'La FC media debe ser un número mayor o igual a cero.';
        return;
      }
      hr = Math.round(parsed);
    }
    if (caloriesValue) {
      const parsed = Number(caloriesValue);
      if (!Number.isFinite(parsed) || parsed < 0) {
        editError = 'Las calorías deben ser un número mayor o igual a cero.';
        return;
      }
      calories = Math.round(parsed);
    }
    if (setsValue) {
      const parsed = Number(setsValue);
      if (!Number.isFinite(parsed) || parsed < 0) {
        editError = 'Las series deben ser un número mayor o igual a cero.';
        return;
      }
      sets = Math.round(parsed);
    }

    let startedAt: string | null = null;
    if (editStartedAt) {
      const date = new Date(editStartedAt);
      if (Number.isNaN(date.getTime())) {
        editError = 'La fecha y hora no son válidas.';
        return;
      }
      startedAt = date.toISOString();
    }

    const body: ActivityUpdate = {
      sport_name: sport,
      location: editLocation.trim() || null,
      started_at: startedAt,
      distance_meters: distance,
      duration_seconds: duration,
      avg_hr: hr,
      calories: calories,
      sets: sets
    };

    savingEdit = true;
    editError = null;
    try {
      await updateActivity(editing.id, body);
      editDialog?.close();
      await loadPage(true);
    } catch (cause) {
      editError =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo guardar la actividad. Intenta de nuevo.';
    } finally {
      savingEdit = false;
    }
  }

  function openDelete(activity: Activity) {
    deleteTarget = activity;
    deleteError = null;
    deleteDialog?.showModal();
  }

  function closeDelete() {
    deleteDialog?.close();
  }

  async function confirmDelete() {
    if (!deleteTarget) return;
    deleting = true;
    deleteError = null;
    try {
      await deleteActivity(deleteTarget.id);
      deleteDialog?.close();
      await loadPage(true);
    } catch (cause) {
      deleteError =
        cause instanceof ApiError
          ? cause.message
          : 'No se pudo eliminar la actividad. Intenta de nuevo.';
    } finally {
      deleting = false;
    }
  }

  onMount(() => {
    void loadPage(true);
  });

  $effect(() => {
    if (!sentinel || loading || loadingMore || !hasMore || pageError) return;

    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          void loadPage(false);
        }
      },
      { rootMargin: '300px' }
    );
    observer.observe(sentinel);
    return () => observer.disconnect();
  });
</script>

<svelte:head>
  <title>Mamayo · Actividades</title>
</svelte:head>

{#snippet activityActions(activity: Activity)}
  <div class="flex justify-end gap-1">
    <button
      type="button"
      onclick={() => openEdit(activity)}
      aria-label="Editar {activity.sport_name} del {formatDateTime(activity.started_at)}"
      title="Editar actividad"
      class="flex h-8 w-8 items-center justify-center rounded-lg border border-stone-200 text-stone-600 transition hover:bg-stone-100"
    >
      <svg
        aria-hidden="true"
        viewBox="0 0 24 24"
        class="h-4 w-4"
        fill="none"
        stroke="currentColor"
        stroke-width="1.8"
        stroke-linecap="round"
        stroke-linejoin="round"
      >
        <path d="M4 20h4l10-10-4-4L4 16v4zM13 5l4 4" />
      </svg>
    </button>
    <button
      type="button"
      onclick={() => openDelete(activity)}
      aria-label="Eliminar {activity.sport_name} del {formatDateTime(activity.started_at)}"
      title="Eliminar actividad"
      class="flex h-8 w-8 items-center justify-center rounded-lg border border-stone-200 text-red-600 transition hover:bg-red-50"
    >
      <svg
        aria-hidden="true"
        viewBox="0 0 24 24"
        class="h-4 w-4"
        fill="none"
        stroke="currentColor"
        stroke-width="1.8"
        stroke-linecap="round"
        stroke-linejoin="round"
      >
        <path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 11v6M14 11v6" />
      </svg>
    </button>
    <button
      type="button"
      onclick={() => void openNotes(activity)}
      aria-label="Agregar notas a {activity.sport_name} del {formatDateTime(activity.started_at)}"
      title="Agregar notas"
      class="flex h-8 w-8 items-center justify-center rounded-lg border border-stone-200 text-stone-600 transition hover:bg-stone-100"
    >
      <svg
        aria-hidden="true"
        viewBox="0 0 24 24"
        class="h-4 w-4"
        fill="none"
        stroke="currentColor"
        stroke-width="1.8"
        stroke-linecap="round"
        stroke-linejoin="round"
      >
        <path d="M5 4h9l4 4v12H5zM13 4v5h5M8 12h6M8 16h4" />
      </svg>
    </button>
    <button
      type="button"
      onclick={() => void openAnalysis(activity)}
      aria-label="Generar análisis IA de {activity.sport_name} del {formatDateTime(activity.started_at)}"
      title="Análisis con IA"
      class="flex h-8 w-8 items-center justify-center rounded-lg border border-stone-200 text-stone-600 transition hover:bg-stone-100"
    >
      <svg
        aria-hidden="true"
        viewBox="0 0 24 24"
        class="h-4 w-4"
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
  </div>
{/snippet}

<div class="min-h-screen">
  <header class="border-b border-stone-200 bg-white">
    <div class="mx-auto max-w-6xl px-4 py-4">
      <div
        class="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between"
      >
        <div>
          <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
            Mamayo
          </p>
          <h1 class="text-2xl font-semibold tracking-tight text-stone-900">
            Actividades
          </h1>
        </div>
        <div class="flex items-center justify-between gap-3 sm:justify-end">
          <SyncButton
            onstart={startSync}
            onsynced={handleSynced}
            onerror={handleSyncError}
          />
          <a
            href="/"
            class="shrink-0 text-sm font-medium text-orange-700 hover:text-orange-800"
          >
            ← Volver al dashboard
          </a>
        </div>
      </div>
    </div>
  </header>

  <main class="mx-auto max-w-6xl px-4 py-6">
    {#if syncNotice}
      <div
        class="mb-4 flex items-start justify-between gap-3 rounded-xl border px-4 py-3 text-sm {syncNotice.tone ===
        'error'
          ? 'border-red-200 bg-red-50 text-red-900'
          : 'border-emerald-200 bg-emerald-50 text-emerald-900'}"
      >
        <p
          role={syncNotice.tone === 'error' ? 'alert' : 'status'}
          aria-live="polite"
        >
          {syncNotice.text}
        </p>
        <button
          type="button"
          onclick={() => (syncNotice = null)}
          class="shrink-0 rounded-lg border px-3 py-1.5 font-medium transition {syncNotice.tone ===
          'error'
            ? 'border-red-300 bg-white text-red-800 hover:bg-red-100'
            : 'border-emerald-300 bg-white text-emerald-800 hover:bg-emerald-100'}"
        >
          Cerrar
        </button>
      </div>
    {/if}

    {#if error}
      <div
        role="alert"
        class="flex flex-col gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-900 sm:flex-row sm:items-center sm:justify-between"
      >
        <p>{error}</p>
        <button
          type="button"
          onclick={retry}
          class="shrink-0 rounded-lg border border-red-300 bg-white px-3 py-1.5 font-medium text-red-800 transition hover:bg-red-100"
        >
          Reintentar
        </button>
      </div>
    {:else}
      <div class="hidden overflow-x-auto rounded-2xl border border-stone-200 bg-white shadow-sm md:block">
        <table class="w-full min-w-[980px] text-left text-sm" aria-label="Historial de actividades">
          <thead class="bg-stone-50 text-xs uppercase tracking-wide text-stone-500">
            <tr>
              <th scope="col" class="px-4 py-3 font-medium">Fecha</th>
              <th scope="col" class="px-4 py-3 font-medium">Deporte</th>
              <th scope="col" class="px-4 py-3 text-right font-medium">Distancia</th>
              <th scope="col" class="px-4 py-3 text-right font-medium">Duración</th>
              <th scope="col" class="px-4 py-3 text-right font-medium">Ritmo</th>
              <th scope="col" class="px-4 py-3 text-right font-medium">FC</th>
              <th scope="col" class="px-4 py-3 text-center font-medium">FIT</th>
              <th scope="col" class="px-4 py-3 text-right font-medium">Acciones</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-stone-100">
            {#if loading}
              {#each [1, 2, 3, 4, 5] as row (row)}
                <tr>
                  <td colspan="8" class="px-4 py-4">
                    <div class="h-5 animate-pulse rounded bg-stone-100"></div>
                  </td>
                </tr>
              {/each}
            {:else if items.length === 0}
              <tr>
                <td colspan="8" class="px-4 py-10 text-center text-stone-500">
                  Todavía no hay actividades registradas.
                </td>
              </tr>
            {:else}
              {#each items as activity (activity.id)}
                <tr class="hover:bg-stone-50">
                  <td class="whitespace-nowrap px-4 py-3 text-stone-600">
                    {formatDateTime(activity.started_at)}
                  </td>
                  <td class="px-4 py-3 font-medium text-stone-900">
                    {activity.sport_name}
                  </td>
                  <td class="tabular px-4 py-3 text-right text-stone-700">
                    {formatDistance(activity.distance_meters)}
                  </td>
                  <td class="tabular px-4 py-3 text-right text-stone-700">
                    {formatDuration(activity.duration_seconds)}
                  </td>
                  <td class="tabular px-4 py-3 text-right text-stone-700">
                    {formatPace(activity.avg_pace_seconds_per_km)}
                  </td>
                  <td class="tabular px-4 py-3 text-right text-stone-700">
                    {formatHeartRate(activity.avg_hr)}
                  </td>
                  <td class="px-4 py-3 text-center">
                    {#if activity.has_fit_file}
                      <span class="rounded-full bg-emerald-50 px-2 py-0.5 text-xs font-medium text-emerald-700">
                        Sí
                      </span>
                    {:else}
                      <span class="text-stone-400">—</span>
                    {/if}
                  </td>
                  <td class="px-4 py-3">
                    {@render activityActions(activity)}
                  </td>
                </tr>
              {/each}
            {/if}
          </tbody>
        </table>
      </div>

      <div class="space-y-3 md:hidden">
        {#if loading}
          {#each [1, 2, 3] as row (row)}
            <div class="h-32 animate-pulse rounded-2xl border border-stone-200 bg-white"></div>
          {/each}
        {:else if items.length === 0}
          <p class="rounded-2xl border border-stone-200 bg-white px-4 py-10 text-center text-sm text-stone-500">
            Todavía no hay actividades registradas.
          </p>
        {:else}
          <ul class="space-y-3">
            {#each items as activity (activity.id)}
              <li class="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
                <div class="flex items-start justify-between gap-3">
                  <p class="font-semibold text-stone-900">{activity.sport_name}</p>
                  {@render activityActions(activity)}
                </div>
                <div class="mt-3 grid grid-cols-3 gap-3">
                  <div>
                    <p class="text-xs uppercase tracking-wide text-stone-500">Fecha</p>
                    <p class="tabular mt-1 text-sm text-stone-700">{formatDate(activity.started_at)}</p>
                  </div>
                  <div class="text-center">
                    <p class="text-xs uppercase tracking-wide text-stone-500">Distancia</p>
                    <p class="tabular mt-1 text-sm text-stone-700">{formatDistance(activity.distance_meters)}</p>
                  </div>
                  <div class="text-right">
                    <p class="text-xs uppercase tracking-wide text-stone-500">Ritmo</p>
                    <p class="tabular mt-1 text-sm text-stone-700">{formatPace(activity.avg_pace_seconds_per_km)}</p>
                  </div>
                </div>
                <p class="mt-3 text-xs text-stone-500">
                  {formatDuration(activity.duration_seconds)}
                  · {formatHeartRate(activity.avg_hr)}
                  · FIT {activity.has_fit_file ? 'Sí' : '—'}
                </p>
              </li>
            {/each}
          </ul>
        {/if}
      </div>

      <div bind:this={sentinel} class="h-1"></div>

      {#if pageError}
        <div
          role="alert"
          class="mt-4 flex flex-col gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-900 sm:flex-row sm:items-center sm:justify-between"
        >
          <p>{pageError}</p>
          <button
            type="button"
            onclick={loadMore}
            class="shrink-0 rounded-lg border border-red-300 bg-white px-3 py-1.5 font-medium text-red-800 transition hover:bg-red-100"
          >
            Reintentar
          </button>
        </div>
      {/if}

      {#if hasMore && !loading}
        <div class="mt-4 flex justify-center">
          <button
            type="button"
            onclick={loadMore}
            disabled={loadingMore}
            class="rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {loadingMore ? 'Cargando…' : 'Cargar más'}
          </button>
        </div>
      {/if}
    {/if}
  </main>
</div>

<dialog
  bind:this={editDialog}
  class="m-auto w-[min(94vw,34rem)] rounded-2xl border border-stone-200 bg-white p-0 shadow-xl backdrop:bg-stone-900/40"
  aria-label="Editar actividad"
>
  <form
    class="p-5"
    onsubmit={(event) => {
      event.preventDefault();
      void saveEdit();
    }}
  >
    <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
      Editar actividad
    </p>
    <h2 id="edit-activity-title" class="mt-1 text-lg font-semibold text-stone-900">
      {editing?.sport_name ?? 'Actividad'}
    </h2>
    <p class="mt-1 text-sm text-stone-500">
      Los cambios se conservan aunque COROS vuelva a sincronizar.
    </p>

    <div class="mt-4 grid gap-3 sm:grid-cols-2">
      <label for="edit-sport" class="block text-sm font-medium text-stone-700">
        Deporte
        <input
          id="edit-sport"
          type="text"
          bind:value={editSport}
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label for="edit-location" class="block text-sm font-medium text-stone-700">
        Ubicación
        <input
          id="edit-location"
          type="text"
          bind:value={editLocation}
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label for="edit-started" class="block text-sm font-medium text-stone-700">
        Fecha y hora
        <input
          id="edit-started"
          type="datetime-local"
          bind:value={editStartedAt}
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label for="edit-distance" class="block text-sm font-medium text-stone-700">
        Distancia (km)
        <input
          id="edit-distance"
          type="text"
          inputmode="decimal"
          bind:value={editDistanceKm}
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label for="edit-duration" class="block text-sm font-medium text-stone-700">
        Duración (min)
        <input
          id="edit-duration"
          type="text"
          inputmode="numeric"
          bind:value={editDurationMin}
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label for="edit-hr" class="block text-sm font-medium text-stone-700">
        FC media (ppm)
        <input
          id="edit-hr"
          type="text"
          inputmode="numeric"
          bind:value={editAvgHr}
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label for="edit-calories" class="block text-sm font-medium text-stone-700">
        Calorías
        <input
          id="edit-calories"
          type="text"
          inputmode="numeric"
          bind:value={editCalories}
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label for="edit-sets" class="block text-sm font-medium text-stone-700">
        Series
        <input
          id="edit-sets"
          type="text"
          inputmode="numeric"
          bind:value={editSets}
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
    </div>

    {#if editError}
      <p role="alert" class="mt-3 text-sm text-red-700">{editError}</p>
    {/if}

    <div class="mt-5 flex justify-end gap-2">
      <button
        type="button"
        onclick={closeEdit}
        class="rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50"
      >
        Cancelar
      </button>
      <button
        type="submit"
        disabled={savingEdit}
        class="rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {savingEdit ? 'Guardando…' : 'Guardar'}
      </button>
    </div>
  </form>
</dialog>

<dialog
  bind:this={deleteDialog}
  class="m-auto w-[min(92vw,28rem)] rounded-2xl border border-stone-200 bg-white p-0 shadow-xl backdrop:bg-stone-900/40"
  aria-labelledby="delete-activity-title"
>
  <div class="p-5">
    <p class="text-xs font-semibold uppercase tracking-[0.2em] text-red-600">
      Eliminar actividad
    </p>
    <h2 id="delete-activity-title" class="mt-1 text-lg font-semibold text-stone-900">
      ¿Eliminar {deleteTarget?.sport_name ?? 'actividad'}?
    </h2>
    <p class="mt-2 text-sm text-stone-600">
      Del {formatDateTime(deleteTarget?.started_at ?? null)}. Dejará de aparecer en
      el listado y la sincronización no la revivirá.
    </p>

    {#if deleteError}
      <p role="alert" class="mt-3 text-sm text-red-700">{deleteError}</p>
    {/if}

    <div class="mt-5 flex justify-end gap-2">
      <button
        type="button"
        onclick={closeDelete}
        class="rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50"
      >
        Cancelar
      </button>
      <button
        type="button"
        onclick={() => void confirmDelete()}
        disabled={deleting}
        class="rounded-xl bg-red-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-red-700 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {deleting ? 'Eliminando…' : 'Eliminar'}
      </button>
    </div>
  </div>
</dialog>

<dialog
  bind:this={notesDialog}
  class="m-auto w-[min(94vw,34rem)] rounded-2xl border border-stone-200 bg-white p-0 shadow-xl backdrop:bg-stone-900/40"
  aria-label="Notas de la actividad"
>
  <div class="p-5">
    <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
      Notas
    </p>
    <h2 class="mt-1 text-lg font-semibold text-stone-900">
      {notesActivity?.sport_name ?? 'Actividad'}
    </h2>
    <p class="mt-1 text-sm text-stone-500">
      {formatDateTime(notesActivity?.started_at ?? null)}
    </p>

    {#if notesLoading}
      <p class="mt-4 text-sm text-stone-500">Cargando notas…</p>
    {:else if notes.length}
      <ul class="mt-4 max-h-60 space-y-2 overflow-y-auto">
        {#each notes as note (note.id)}
          <li class="rounded-xl border border-stone-200 bg-stone-50 p-3">
            <p class="whitespace-pre-wrap text-sm text-stone-800">{note.content}</p>
            <div class="mt-2 flex items-center justify-between gap-3 text-xs text-stone-500">
              <span>{formatDateTime(note.created_at)}</span>
              <div class="flex gap-2">
                <button
                  type="button"
                  onclick={() => startEditNote(note)}
                  class="font-medium text-orange-700 hover:text-orange-800"
                >
                  Editar
                </button>
                <button
                  type="button"
                  onclick={() => void removeNote(note)}
                  class="font-medium text-red-600 hover:text-red-700"
                >
                  Eliminar
                </button>
              </div>
            </div>
          </li>
        {/each}
      </ul>
    {:else}
      <p class="mt-4 rounded-xl bg-stone-50 px-3 py-6 text-center text-sm text-stone-500">
        Todavía no hay notas para esta actividad.
      </p>
    {/if}

    <label for="note-content" class="mt-4 block text-sm font-medium text-stone-700">
      {editingNoteId === null ? 'Nueva nota' : 'Editar nota'}
    </label>
    <textarea
      id="note-content"
      bind:value={noteContent}
      rows="4"
      class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
      placeholder="¿Cómo te sentiste?"
    ></textarea>

    {#if notesError}
      <p role="alert" class="mt-2 text-sm text-red-700">{notesError}</p>
    {/if}

    <div class="mt-5 flex flex-wrap justify-end gap-2">
      <button
        type="button"
        onclick={closeNotes}
        class="rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50"
      >
        Cerrar
      </button>
      {#if editingNoteId !== null}
        <button
          type="button"
          onclick={cancelNoteEdit}
          class="rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50"
        >
          Cancelar
        </button>
      {/if}
      <button
        type="button"
        onclick={() => void saveNote()}
        disabled={savingNote || notesLoading}
        class="rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {savingNote
          ? 'Guardando…'
          : editingNoteId === null
            ? 'Agregar nota'
            : 'Guardar'}
      </button>
    </div>
  </div>
</dialog>

<dialog
  bind:this={analysisDialog}
  class="m-auto w-[min(94vw,34rem)] rounded-2xl border border-stone-200 bg-white p-0 shadow-xl backdrop:bg-stone-900/40"
  aria-label="Análisis con IA"
>
  <div class="p-5">
    <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
      Análisis con IA
    </p>
    <h2 class="mt-1 text-lg font-semibold text-stone-900">
      {analysisActivity?.sport_name ?? 'Actividad'}
    </h2>
    <p class="mt-1 text-sm text-stone-500">
      {formatDateTime(analysisActivity?.started_at ?? null)}
    </p>

    {#if analysisLoading}
      <p class="mt-4 text-sm text-stone-500">Cargando último análisis…</p>
    {:else}
      {#if analysis}
        <div class="mt-4 rounded-xl bg-stone-50 p-3">
          {#if analysis.status === 'completed'}
            <p class="whitespace-pre-wrap text-sm text-stone-800">{analysis.content}</p>
          {:else}
            <p class="text-sm text-red-700">
              {analysis.error ?? 'El análisis no se pudo completar.'}
            </p>
          {/if}
          <p class="mt-2 text-xs text-stone-500">
            {analysis.provider} · {analysis.model} · {formatDateTime(analysis.created_at)}
          </p>
        </div>
      {:else}
        <p class="mt-4 rounded-xl bg-stone-50 px-3 py-6 text-center text-sm text-stone-500">
          Todavía no hay análisis para esta actividad.
        </p>
      {/if}

      {#if analysisError}
        <p role="alert" class="mt-2 text-sm text-red-700">{analysisError}</p>
      {/if}

      <div class="mt-5 flex flex-wrap justify-end gap-2">
        <button
          type="button"
          onclick={closeAnalysis}
          class="rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50"
        >
          Cerrar
        </button>
        <button
          type="button"
          onclick={() => void runAnalysis()}
          disabled={analysisRunning}
          class="rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {analysisRunning
            ? 'Analizando…'
            : analysis
              ? 'Regenerar análisis'
              : 'Generar análisis'}
        </button>
      </div>
    {/if}
  </div>
</dialog>
