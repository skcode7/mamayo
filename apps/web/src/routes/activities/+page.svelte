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
    fetchSessionExercises,
    generateAnalysis,
    saveExerciseFeedback,
    updateActivity,
    updateNote,
    type Activity,
    type ActivityAnalysis,
    type ActivityNote,
    type ActivityUpdate,
    type SessionExercise,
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
  let indication = $state('');
  let exercises = $state<SessionExercise[]>([]);
  let exercisesLoading = $state(false);
  let exercisesError = $state<string | null>(null);
  let drafts = $state<Record<string, string>>({});
  let exerciseStatus = $state<Record<string, 'saving' | 'saved' | 'error'>>({});
  let feedbackNote = $state<ActivityNote | null>(null);
  let sessionFeedback = $state('');
  let savingFeedback = $state(false);
  let feedbackError = $state<string | null>(null);
  let feedbackNotice = $state<string | null>(null);
  let noteKind = $state<'intention' | 'feedback'>('intention');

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
    noteKind = 'intention';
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

  function kindLabel(kind: string): string {
    if (kind === 'feedback') return 'Retroalimentación';
    if (kind === 'indication') return 'Indicación';
    return 'Intención';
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
        await createNote(notesActivity.id, content, noteKind);
        noteKind = 'intention';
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

  function errorText(cause: unknown, fallback: string): string {
    return cause instanceof ApiError ? cause.message : fallback;
  }

  function formatNumber(value: number): string {
    return String(Math.round(value * 10) / 10).replace('.', ',');
  }

  function formatReps(reps: (number | null)[], durations: (number | null)[]): string {
    const values = reps.filter((value): value is number => value != null);
    if (values.length && values.length === reps.length) {
      return values.every((value) => value === values[0])
        ? String(values[0])
        : values.join('/');
    }
    if (
      durations.length &&
      durations.every((value) => value != null && value === durations[0])
    ) {
      return formatDuration(durations[0]);
    }
    return values.length ? values.join('/') : '—';
  }

  function formatWeightRange(min: number | null, max: number | null): string {
    if (min == null || max == null) return '—';
    if (min === max) return `${formatNumber(min)} kg`;
    return `${formatNumber(min)}–${formatNumber(max)} kg`;
  }

  function formatFc(avg: number | null, max: number | null): string {
    if (avg == null) return '—';
    return `${Math.round(avg)}/${max ?? '—'} ppm`;
  }

  async function loadAnalysisInputs(activityId: number) {
    exercisesLoading = true;
    exercisesError = null;
    feedbackError = null;
    try {
      const list = await fetchSessionExercises(activityId);
      exercises = list.items;
      drafts = Object.fromEntries(
        list.items.map((item) => [item.key, item.feedback ?? ''])
      );
    } catch (cause) {
      exercises = [];
      exercisesError = errorText(cause, 'No se pudieron cargar los ejercicios.');
    } finally {
      exercisesLoading = false;
    }
    try {
      const page = await fetchNotes(activityId);
      feedbackNote = page.items.find((note) => note.kind === 'feedback') ?? null;
      sessionFeedback = feedbackNote?.content ?? '';
    } catch (cause) {
      feedbackError = errorText(cause, 'No se pudo cargar la retroalimentación.');
    }
  }

  async function openAnalysis(activity: Activity) {
    analysisActivity = activity;
    analysis = null;
    analysisError = null;
    indication = '';
    exercises = [];
    exerciseStatus = {};
    feedbackNotice = null;
    analysisLoading = true;
    analysisDialog?.showModal();
    void loadAnalysisInputs(activity.id);
    try {
      analysis = await fetchLatestAnalysis(activity.id);
    } catch (cause) {
      analysisError = errorText(cause, 'No se pudo cargar el análisis.');
    } finally {
      analysisLoading = false;
    }
  }

  async function runAnalysis() {
    if (!analysisActivity) return;
    analysisRunning = true;
    analysisError = null;
    try {
      analysis = await generateAnalysis(analysisActivity.id, indication);
      indication = '';
    } catch (cause) {
      analysisError = errorText(
        cause,
        'No se pudo generar el análisis. Intenta de nuevo.'
      );
    } finally {
      analysisRunning = false;
    }
  }

  async function saveExercise(item: SessionExercise) {
    if (!analysisActivity) return;
    const content = (drafts[item.key] ?? '').trim();
    if (content === (item.feedback ?? '').trim()) return;
    exerciseStatus = { ...exerciseStatus, [item.key]: 'saving' };
    try {
      await saveExerciseFeedback(analysisActivity.id, item.key, content);
      exercises = exercises.map((row) =>
        row.key === item.key ? { ...row, feedback: content || null } : row
      );
      exerciseStatus = { ...exerciseStatus, [item.key]: 'saved' };
    } catch {
      exerciseStatus = { ...exerciseStatus, [item.key]: 'error' };
    }
  }

  function exerciseStatusText(key: string): string {
    const status = exerciseStatus[key];
    if (status === 'saving') return 'Guardando…';
    if (status === 'saved') return 'Guardado';
    if (status === 'error') return 'No se guardó. Intenta de nuevo.';
    return '';
  }

  async function saveSessionFeedback() {
    if (!analysisActivity || savingFeedback) return;
    const content = sessionFeedback.trim();
    savingFeedback = true;
    feedbackError = null;
    feedbackNotice = null;
    try {
      if (!content) {
        if (feedbackNote) {
          await deleteNote(analysisActivity.id, feedbackNote.id);
          feedbackNote = null;
        }
      } else if (feedbackNote) {
        feedbackNote = await updateNote(analysisActivity.id, feedbackNote.id, content);
      } else {
        feedbackNote = await createNote(analysisActivity.id, content, 'feedback');
      }
      sessionFeedback = content;
      feedbackNotice = 'Retroalimentación guardada.';
    } catch (cause) {
      feedbackError = errorText(
        cause,
        'No se pudo guardar la retroalimentación. Intenta de nuevo.'
      );
    } finally {
      savingFeedback = false;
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
            <p class="text-xs font-medium uppercase tracking-wide text-stone-500">
              {kindLabel(note.kind)}
            </p>
            <p class="mt-1 whitespace-pre-wrap text-sm text-stone-800">{note.content}</p>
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

    {#if editingNoteId === null}
      <label class="mt-4 block text-sm font-medium text-stone-700">
        Tipo
        <select
          bind:value={noteKind}
          class="mt-1 w-full rounded-xl border border-stone-300 bg-white px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        >
          <option value="intention">Intención</option>
          <option value="feedback">Retroalimentación</option>
        </select>
      </label>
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
  class="m-auto max-h-[90vh] w-[min(94vw,44rem)] overflow-y-auto rounded-2xl border border-stone-200 bg-white p-0 shadow-xl backdrop:bg-stone-900/40"
  aria-labelledby="analysis-title"
>
  <div class="p-5">
    <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
      Análisis con IA
    </p>
    <h2 id="analysis-title" class="mt-1 text-lg font-semibold text-stone-900">
      {analysisActivity?.sport_name ?? 'Actividad'}
    </h2>
    <p class="mt-1 text-sm text-stone-500">
      {formatDateTime(analysisActivity?.started_at ?? null)}
    </p>

    <section class="mt-5" aria-labelledby="analysis-result-title">
      <h3 id="analysis-result-title" class="text-sm font-semibold text-stone-900">
        Último análisis
      </h3>
      {#if analysisLoading}
        <p class="mt-2 text-sm text-stone-500">Cargando último análisis…</p>
      {:else if analysis}
        <div class="mt-2 rounded-xl bg-stone-50 p-3">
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
        <p class="mt-2 rounded-xl bg-stone-50 px-3 py-4 text-center text-sm text-stone-500">
          Todavía no hay análisis para esta actividad.
        </p>
      {/if}
      {#if analysisError}
        <p role="alert" class="mt-2 text-sm text-red-700">{analysisError}</p>
      {/if}
    </section>

    <section class="mt-6" aria-labelledby="indication-title">
      <h3 id="indication-title" class="text-sm font-semibold text-stone-900">
        Indicación adicional
      </h3>
      <p class="mt-1 text-sm text-stone-500">
        Lo que el registro no muestra: sensaciones, molestias o algo que no
        completaste. Se guarda como nota y se envía al análisis.
      </p>
      <textarea
        bind:value={indication}
        rows="3"
        maxlength="1000"
        disabled={analysisRunning}
        aria-label="Indicación adicional para el análisis"
        placeholder="Ej.: me sentí bien; molestia leve en el tobillo; no completé la última serie."
        class="mt-2 w-full rounded-xl border border-stone-300 px-3 py-2 text-sm text-stone-900 outline-none focus:border-orange-500 disabled:bg-stone-50"
      ></textarea>
      <div class="mt-3 flex justify-end">
        <button
          type="button"
          onclick={() => void runAnalysis()}
          disabled={analysisRunning || analysisLoading}
          class="rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {analysisRunning
            ? 'Analizando…'
            : analysis
              ? 'Regenerar análisis'
              : 'Generar análisis'}
        </button>
      </div>
    </section>

    <section class="mt-6" aria-labelledby="exercises-title">
      <h3 id="exercises-title" class="text-sm font-semibold text-stone-900">
        Ejercicios
      </h3>
      {#if exercisesLoading}
        <p class="mt-2 text-sm text-stone-500">Cargando ejercicios…</p>
      {:else if exercisesError}
        <p role="alert" class="mt-2 text-sm text-red-700">{exercisesError}</p>
      {:else if exercises.length === 0}
        <p class="mt-2 rounded-xl bg-stone-50 px-3 py-4 text-center text-sm text-stone-500">
          Sin detalle de series para esta actividad.
        </p>
      {:else}
        <div class="mt-3 hidden overflow-x-auto rounded-xl border border-stone-200 sm:block">
          <table class="w-full text-left text-xs">
            <thead class="bg-stone-50 text-stone-500">
              <tr>
                <th class="px-2 py-2 font-medium">Ejercicio</th>
                <th class="px-2 py-2 font-medium">Series</th>
                <th class="px-2 py-2 font-medium">Reps / tiempo</th>
                <th class="px-2 py-2 font-medium">Peso</th>
                <th class="px-2 py-2 font-medium">Descanso</th>
                <th class="px-2 py-2 font-medium">FC</th>
                <th class="w-44 px-2 py-2 font-medium">Retroalimentación</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-stone-100">
              {#each exercises as item (item.key)}
                <tr class="align-top text-stone-700">
                  <td class="px-2 py-2 font-medium text-stone-900">{item.label}</td>
                  <td class="tabular px-2 py-2">{item.series}</td>
                  <td class="tabular px-2 py-2">
                    {formatReps(item.repetitions, item.duration_seconds)}
                  </td>
                  <td class="tabular px-2 py-2">
                    {formatWeightRange(item.weight_min_kg, item.weight_max_kg)}
                  </td>
                  <td class="tabular px-2 py-2">
                    {item.rest_avg_seconds != null ? `${item.rest_avg_seconds} s` : '—'}
                  </td>
                  <td class="tabular px-2 py-2">{formatFc(item.avg_hr, item.max_hr)}</td>
                  <td class="px-2 py-2">
                    <textarea
                      rows="2"
                      aria-label={`Retroalimentación de ${item.label}`}
                      bind:value={drafts[item.key]}
                      onblur={() => void saveExercise(item)}
                      placeholder="Puedo subir peso…"
                      class="w-full rounded-lg border border-stone-300 px-2 py-1 text-xs text-stone-900 outline-none focus:border-orange-500"
                    ></textarea>
                    <p class="mt-1 min-h-4 text-[11px] text-stone-500" aria-live="polite">
                      {exerciseStatusText(item.key)}
                    </p>
                  </td>
                </tr>
              {/each}
            </tbody>
          </table>
        </div>

        <ul class="mt-3 space-y-3 sm:hidden">
          {#each exercises as item (item.key)}
            <li class="rounded-xl border border-stone-200 p-3">
              <div class="flex items-baseline justify-between gap-3">
                <p class="text-sm font-semibold text-stone-900">{item.label}</p>
                <p class="text-xs text-stone-500">{item.series} series</p>
              </div>
              <dl class="mt-2 grid grid-cols-2 gap-x-3 gap-y-2 text-sm sm:grid-cols-4">
                <div>
                  <dt class="text-xs text-stone-500">Reps / tiempo</dt>
                  <dd class="tabular text-stone-800">
                    {formatReps(item.repetitions, item.duration_seconds)}
                  </dd>
                </div>
                <div>
                  <dt class="text-xs text-stone-500">Peso</dt>
                  <dd class="tabular text-stone-800">
                    {formatWeightRange(item.weight_min_kg, item.weight_max_kg)}
                  </dd>
                </div>
                <div>
                  <dt class="text-xs text-stone-500">Descanso</dt>
                  <dd class="tabular text-stone-800">
                    {item.rest_avg_seconds != null ? `${item.rest_avg_seconds} s` : '—'}
                  </dd>
                </div>
                <div>
                  <dt class="text-xs text-stone-500">FC media/máx</dt>
                  <dd class="tabular text-stone-800">
                    {formatFc(item.avg_hr, item.max_hr)}
                  </dd>
                </div>
              </dl>
              <label class="mt-3 block text-xs font-medium text-stone-600">
                Retroalimentación de este ejercicio
                <textarea
                  rows="2"
                  bind:value={drafts[item.key]}
                  onblur={() => void saveExercise(item)}
                  placeholder="Ej.: puedo subir 2,5 kg; la última serie costó."
                  class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-sm text-stone-900 outline-none focus:border-orange-500"
                ></textarea>
              </label>
              <p class="mt-1 min-h-4 text-xs text-stone-500" aria-live="polite">
                {exerciseStatusText(item.key)}
              </p>
            </li>
          {/each}
        </ul>
      {/if}
    </section>

    <section class="mt-6" aria-labelledby="session-feedback-title">
      <h3 id="session-feedback-title" class="text-sm font-semibold text-stone-900">
        Retroalimentación de la sesión
      </h3>
      <p class="mt-1 text-sm text-stone-500">
        Cómo te sentiste en general, qué costó y qué ajustarías.
      </p>
      <textarea
        bind:value={sessionFeedback}
        rows="3"
        aria-label="Retroalimentación de la sesión"
        placeholder="Ej.: las últimas costaron; el calor pesó."
        class="mt-2 w-full rounded-xl border border-stone-300 px-3 py-2 text-sm text-stone-900 outline-none focus:border-orange-500"
      ></textarea>
      {#if feedbackError}
        <p role="alert" class="mt-2 text-sm text-red-700">{feedbackError}</p>
      {/if}
      {#if feedbackNotice}
        <p role="status" class="mt-2 text-sm text-emerald-700">{feedbackNotice}</p>
      {/if}
      <div class="mt-3 flex justify-end">
        <button
          type="button"
          onclick={() => void saveSessionFeedback()}
          disabled={savingFeedback}
          class="rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50 disabled:opacity-50"
        >
          {savingFeedback ? 'Guardando…' : 'Guardar retroalimentación'}
        </button>
      </div>
    </section>

    <div class="mt-6 flex justify-end">
      <button
        type="button"
        onclick={closeAnalysis}
        class="rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50"
      >
        Cerrar
      </button>
    </div>
  </div>
</dialog>
