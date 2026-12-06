<script lang="ts">
  import { goto } from '$app/navigation';
  import { onMount } from 'svelte';

  import {
    ApiError,
    addWeight,
    applyCorosImport,
    fetchHealthPage,
    fetchProfile,
    fetchProfileHistory,
    fetchWeights,
    importCorosProfile,
    updateProfile,
    type ApplyImportRequest,
    type FitnessInput,
    type FitnessRead,
    type HealthPage,
    type Profile,
    type TrainingPreferences,
    type WeightRead
  } from '$lib/api/client';
  import {
    formatDate,
    formatDuration,
    formatHeartRate,
    formatMetric,
    formatPace
  } from '$lib/format';

  type Tab = 'datos' | 'peso' | 'salud' | 'predicciones';
  type ProposalKey =
    | 'nickname'
    | 'height_cm'
    | 'birth_date'
    | 'gender'
    | 'weight_kg'
    | 'fitness';
  type Proposal = {
    key: ProposalKey;
    label: string;
    current: string;
    incoming: string;
  };
  type HrZone = {
    zone: number;
    min_bpm: number;
    max_bpm: number;
    label: string;
  };
  type HealthRow = HealthPage['items'][number];
  type TrainingEquipment = NonNullable<TrainingPreferences['equipment']>[number];
  type TrainingSport = NonNullable<
    TrainingPreferences['preferred_sports']
  >[number];

  const WEEKDAYS: { value: number; label: string }[] = [
    { value: 0, label: 'Lun' },
    { value: 1, label: 'Mar' },
    { value: 2, label: 'Mié' },
    { value: 3, label: 'Jue' },
    { value: 4, label: 'Vie' },
    { value: 5, label: 'Sáb' },
    { value: 6, label: 'Dom' }
  ];
  const EQUIPMENT: { value: TrainingEquipment; label: string }[] = [
    { value: 'gym', label: 'Acceso a gimnasio' },
    { value: 'dumbbells', label: 'Mancuernas' },
    { value: 'barbell', label: 'Barra' },
    { value: 'bands', label: 'Bandas elásticas' },
    { value: 'bodyweight', label: 'Peso corporal' },
    { value: 'treadmill', label: 'Caminadora' },
    { value: 'bike', label: 'Bicicleta' }
  ];
  const SPORTS: { value: TrainingSport; label: string }[] = [
    { value: 'running', label: 'Running' },
    { value: 'strength', label: 'Fuerza' },
    { value: 'cycling', label: 'Ciclismo' },
    { value: 'gym', label: 'Gimnasio' }
  ];

  const TABS: { id: Tab; label: string }[] = [
    { id: 'datos', label: 'Datos' },
    { id: 'peso', label: 'Peso' },
    { id: 'salud', label: 'Sueño-HRV-FC' },
    { id: 'predicciones', label: 'Predicciones' }
  ];

  const ZONE_COLORS: Record<number, string> = {
    1: '#3B82F6',
    2: '#22D3EE',
    3: '#22C55E',
    4: '#FB923C',
    5: '#E11D48'
  };

  const PREDICTIONS: { key: string; label: string }[] = [
    { key: 'five_k', label: '5 km' },
    { key: 'ten_k', label: '10 km' },
    { key: 'half_marathon', label: 'Media maratón' },
    { key: 'marathon', label: 'Maratón' }
  ];

  let tab = $state<Tab>('datos');
  let loading = $state(true);
  let saving = $state(false);
  let importing = $state(false);
  let accepting = $state<ProposalKey | 'all' | null>(null);
  let addingWeight = $state(false);
  let weightError = $state<string | null>(null);
  let loadingMoreHealth = $state(false);
  let error = $state<string | null>(null);
  let notice = $state<string | null>(null);
  let profile = $state<Profile | null>(null);
  let weights = $state<WeightRead[]>([]);
  let fitness = $state<FitnessInput | null>(null);
  let fitnessHistory = $state<FitnessRead[]>([]);
  let draft = $state<Awaited<ReturnType<typeof importCorosProfile>> | null>(
    null
  );

  let healthItems = $state<HealthRow[]>([]);
  let healthTotal = $state(0);
  let healthOffset = $state(0);
  let healthHasMore = $state(false);

  let nickname = $state('');
  let heightCm = $state('');
  let birthDate = $state('');
  let gender = $state('');
  let timezone = $state('America/Guayaquil');
  let units = $state('metric');
  let maxHr = $state('');
  let restingHr = $state('');

  let trainingWeekdays = $state<number[]>([]);
  let trainingMinutes = $state('');
  let trainingEquipment = $state<TrainingEquipment[]>([]);
  let trainingSports = $state<TrainingSport[]>([]);
  let trainingNotes = $state('');
  let savingTraining = $state(false);
  let trainingError = $state<string | null>(null);
  let trainingNotice = $state<string | null>(null);

  let weightDialog = $state<HTMLDialogElement | null>(null);
  let weightDate = $state(todayIso());
  let weightKg = $state('');
  let bodyFat = $state('');
  let muscleMass = $state('');
  let bodyWater = $state('');
  let boneMass = $state('');
  let visceralFat = $state('');
  let bmr = $state('');
  let metabolicAge = $state('');
  let protein = $state('');
  let weightNotes = $state('');

  let hrZones = $derived((profile?.hr_zones ?? []) as unknown as HrZone[]);
  let proposals = $derived(buildProposals(draft, profile, fitness));
  let corosSummary = $derived(
    draft
      ? [
          draft.nickname ? `nickname ${draft.nickname}` : null,
          draft.height_cm != null ? formatCm(draft.height_cm) : null,
          draft.weight_kg != null ? formatWeight(draft.weight_kg) : null
        ]
          .filter(Boolean)
          .join(' · ')
      : ''
  );
  let predictionSnapshots = $derived(
    fitnessHistory.filter(
      (row) => row.predictions && Object.keys(row.predictions).length > 0
    )
  );

  function messageFor(cause: unknown): string {
    return cause instanceof ApiError
      ? cause.message
      : 'No se pudo conectar con la API.';
  }

  function todayIso(): string {
    const now = new Date();
    const local = new Date(now.getTime() - now.getTimezoneOffset() * 60000);
    return local.toISOString().slice(0, 10);
  }

  function numberOrNull(value: string): number | null {
    const parsed = Number(value.replace(',', '.'));
    return value.trim() && Number.isFinite(parsed) ? parsed : null;
  }

  function intOrNull(value: string): number | null {
    const parsed = numberOrNull(value);
    return parsed == null ? null : Math.round(parsed);
  }

  function zoneColor(zone: number): string {
    return ZONE_COLORS[zone] ?? '#78716c';
  }

  function formatWeight(value: number | null | undefined): string {
    return value == null ? '—' : `${value.toFixed(1).replace('.', ',')} kg`;
  }

  function formatCm(value: number | null | undefined): string {
    return value == null ? '—' : `${value.toFixed(0)} cm`;
  }

  function genderLabel(value: string | null | undefined): string {
    if (value === 'male') return 'Masculino';
    if (value === 'female') return 'Femenino';
    if (value === 'other') return 'Otro';
    return '—';
  }

  function formatRaceTime(seconds: number | null | undefined): string {
    if (seconds == null) return '—';
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const rest = Math.round(seconds % 60);
    if (hours > 0) {
      return `${hours}:${String(minutes).padStart(2, '0')}:${String(rest).padStart(2, '0')}`;
    }
    return `${minutes}:${String(rest).padStart(2, '0')}`;
  }

  function predictionSeconds(
    predictions: Record<string, unknown> | null | undefined,
    key: string
  ): number | null {
    const value = predictions?.[key];
    return typeof value === 'number' ? value : null;
  }

  function fitnessLabel(value: FitnessInput | null): string {
    if (!value) return '—';
    const parts: string[] = [];
    if (value.vo2max != null) parts.push(`VO2max ${value.vo2max}`);
    if (value.running_level != null) parts.push(`Nivel ${value.running_level}`);
    if (value.threshold_pace_seconds_per_km != null) {
      parts.push(formatPace(value.threshold_pace_seconds_per_km));
    }
    return parts.length ? parts.join(' · ') : '—';
  }

  function buildProposals(
    draft: Awaited<ReturnType<typeof importCorosProfile>> | null,
    current: Profile | null,
    latestFitness: FitnessInput | null
  ): Proposal[] {
    if (!draft || !current) return [];
    const rows: Proposal[] = [];
    if (draft.nickname && draft.nickname !== current.nickname) {
      rows.push({
        key: 'nickname',
        label: 'Nickname',
        current: current.nickname ?? '—',
        incoming: draft.nickname
      });
    }
    if (draft.height_cm && draft.height_cm !== current.height_cm) {
      rows.push({
        key: 'height_cm',
        label: 'Altura',
        current: formatCm(current.height_cm),
        incoming: formatCm(draft.height_cm)
      });
    }
    if (draft.birth_date && draft.birth_date !== current.birth_date) {
      rows.push({
        key: 'birth_date',
        label: 'Nacimiento',
        current: formatDate(current.birth_date),
        incoming: formatDate(draft.birth_date)
      });
    }
    if (draft.gender && draft.gender !== current.gender) {
      rows.push({
        key: 'gender',
        label: 'Género',
        current: genderLabel(current.gender),
        incoming: genderLabel(draft.gender)
      });
    }
    if (draft.weight_kg && draft.weight_kg !== current.current_weight_kg) {
      rows.push({
        key: 'weight_kg',
        label: 'Peso',
        current: formatWeight(current.current_weight_kg),
        incoming: formatWeight(draft.weight_kg)
      });
    }
    if (
      draft.fitness &&
      fitnessLabel(draft.fitness) !== fitnessLabel(latestFitness)
    ) {
      rows.push({
        key: 'fitness',
        label: 'Condición física',
        current: fitnessLabel(latestFitness),
        incoming: fitnessLabel(draft.fitness)
      });
    }
    return rows;
  }

  function fill(row: Profile) {
    profile = row;
    nickname = row.nickname ?? '';
    heightCm = row.height_cm ? String(row.height_cm) : '';
    birthDate = row.birth_date ?? '';
    gender = row.gender ?? '';
    timezone = row.timezone;
    units = row.units;
    maxHr = row.max_hr ? String(row.max_hr) : '';
    restingHr = row.resting_hr ? String(row.resting_hr) : '';
  }

  function fillTraining(row: Profile) {
    const prefs = row.training_preferences;
    trainingWeekdays = [...(prefs?.available_weekdays ?? [])];
    trainingMinutes = prefs?.max_session_minutes
      ? String(prefs.max_session_minutes)
      : '';
    trainingEquipment = [...(prefs?.equipment ?? [])];
    trainingSports = [...(prefs?.preferred_sports ?? [])];
    trainingNotes = prefs?.notes ?? '';
  }

  async function refreshSummary() {
    const [row, weightRows, history] = await Promise.all([
      fetchProfile(),
      fetchWeights(),
      fetchProfileHistory(365)
    ]);
    fill(row);
    fillTraining(row);
    weights = weightRows;
    fitnessHistory = history.fitness;
    fitness = history.fitness[0] ?? null;
  }

  async function loadHealth(reset: boolean) {
    if (loadingMoreHealth) return;
    loadingMoreHealth = true;
    error = null;
    try {
      const offset = reset ? 0 : healthOffset;
      const page = await fetchHealthPage(offset, 10);
      healthItems = reset
        ? page.items
        : [...healthItems, ...page.items];
      healthOffset = offset + page.items.length;
      healthTotal = page.total;
      healthHasMore = page.has_more;
    } catch (cause) {
      error = messageFor(cause);
    } finally {
      loadingMoreHealth = false;
    }
  }

  async function load() {
    loading = true;
    error = null;
    try {
      const row = await fetchProfile();
      if (row.onboarding_required) {
        await goto('/onboarding', { replaceState: true });
        return;
      }
      await refreshSummary();
      await loadHealth(true);
    } catch (cause) {
      error = messageFor(cause);
    } finally {
      loading = false;
    }
  }

  async function save() {
    if (saving) return;
    saving = true;
    error = null;
    notice = null;
    try {
      const row = await updateProfile({
        nickname: nickname.trim() || null,
        height_cm: numberOrNull(heightCm),
        birth_date: birthDate || null,
        gender: gender || null,
        timezone,
        units,
        max_hr: numberOrNull(maxHr),
        resting_hr: numberOrNull(restingHr)
      });
      fill(row);
      notice = 'Perfil guardado.';
    } catch (cause) {
      error = messageFor(cause);
    } finally {
      saving = false;
    }
  }

  async function saveTraining() {
    if (savingTraining) return;
    const hasMinutes = trainingMinutes.trim() !== '';
    const minutes = hasMinutes ? numberOrNull(trainingMinutes) : null;
    if (
      hasMinutes &&
      (minutes == null || !Number.isInteger(minutes) || minutes < 1 || minutes > 300)
    ) {
      trainingError = 'La duración debe ser un número entero entre 1 y 300 minutos.';
      return;
    }
    savingTraining = true;
    trainingError = null;
    trainingNotice = null;
    try {
      const row = await updateProfile({
        training_preferences: {
          available_weekdays: [...trainingWeekdays].sort((a, b) => a - b),
          max_session_minutes: minutes,
          equipment: EQUIPMENT.map((item) => item.value).filter((value) =>
            trainingEquipment.includes(value)
          ),
          preferred_sports: SPORTS.map((item) => item.value).filter((value) =>
            trainingSports.includes(value)
          ),
          notes: trainingNotes.trim() || null
        }
      });
      profile = row;
      fillTraining(row);
      trainingNotice = 'Preferencias guardadas.';
    } catch (cause) {
      trainingError = messageFor(cause);
    } finally {
      savingTraining = false;
    }
  }

  async function syncCoros() {
    if (importing) return;
    importing = true;
    error = null;
    notice = null;
    try {
      draft = await importCorosProfile();
      if (proposals.length) {
        notice = 'Revisa los datos de COROS y acepta los que quieras aplicar.';
      } else {
        const values = [
          draft.nickname ? `nickname ${draft.nickname}` : null,
          draft.height_cm != null ? formatCm(draft.height_cm) : null,
          draft.weight_kg != null ? formatWeight(draft.weight_kg) : null
        ].filter(Boolean);
        notice = values.length
          ? `COROS no reporta cambios: ${values.join(' · ')}.`
          : 'Tu perfil ya está al día con COROS.';
      }
    } catch (cause) {
      error = messageFor(cause);
    } finally {
      importing = false;
    }
  }

  function bodyFor(key: ProposalKey): ApplyImportRequest {
    if (!draft) return {};
    switch (key) {
      case 'nickname':
        return { nickname: draft.nickname };
      case 'height_cm':
        return { height_cm: draft.height_cm };
      case 'birth_date':
        return { birth_date: draft.birth_date };
      case 'gender':
        return { gender: draft.gender };
      case 'weight_kg':
        return { weight_kg: draft.weight_kg };
      case 'fitness':
        return { fitness: draft.fitness };
    }
  }

  async function acceptProposal(key: ProposalKey | 'all') {
    if (!draft || accepting) return;
    accepting = key;
    error = null;
    notice = null;
    try {
      const body =
        key === 'all'
          ? proposals.reduce<ApplyImportRequest>(
              (acc, row) => ({ ...acc, ...bodyFor(row.key) }),
              {}
            )
          : bodyFor(key);
      await applyCorosImport(body);
      await refreshSummary();
      if (key === 'all') {
        draft = null;
      } else {
        draft = { ...draft, [key]: null };
      }
      notice = 'Datos de COROS aplicados.';
    } catch (cause) {
      error = messageFor(cause);
    } finally {
      accepting = null;
    }
  }

  function openWeightDialog() {
    weightError = null;
    weightDialog?.showModal();
  }

  function closeWeightDialog() {
    weightDialog?.close();
  }

  async function addWeightEntry() {
    if (addingWeight) return;
    const weight = numberOrNull(weightKg);
    if (!weight || weight <= 0) {
      weightError = 'Ingresa un peso mayor que cero.';
      return;
    }
    addingWeight = true;
    weightError = null;
    error = null;
    notice = null;
    try {
      await addWeight({
        measured_on: weightDate,
        weight_kg: weight,
        body_fat_pct: numberOrNull(bodyFat),
        muscle_mass_kg: numberOrNull(muscleMass),
        body_water_pct: numberOrNull(bodyWater),
        bone_mass_kg: numberOrNull(boneMass),
        visceral_fat: intOrNull(visceralFat),
        bmr_kcal: intOrNull(bmr),
        metabolic_age: intOrNull(metabolicAge),
        protein_pct: numberOrNull(protein),
        notes: weightNotes.trim() || null
      });
      await refreshSummary();
      weightKg = '';
      bodyFat = '';
      muscleMass = '';
      bodyWater = '';
      boneMass = '';
      visceralFat = '';
      bmr = '';
      metabolicAge = '';
      protein = '';
      weightNotes = '';
      closeWeightDialog();
      notice = 'Medida registrada.';
    } catch (cause) {
      weightError = messageFor(cause);
    } finally {
      addingWeight = false;
    }
  }

  onMount(() => {
    void load();
  });
</script>

<svelte:head>
  <title>Mamayo · Perfil</title>
</svelte:head>

<div class="mx-auto min-h-screen max-w-4xl px-4 py-8">
  <div class="flex flex-wrap items-start justify-between gap-3">
    <div>
      <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
        Mamayo
      </p>
      <h1 class="mt-1 text-2xl font-semibold tracking-tight text-stone-900">
        Perfil
      </h1>
      <p class="mt-1 text-sm text-stone-500">
        {profile?.email ?? 'Perfil personal'}
      </p>
    </div>
    <a
      href="/"
      class="shrink-0 text-sm font-medium text-orange-700 hover:text-orange-800"
    >
      ← Volver al dashboard
    </a>
  </div>

  {#if loading}
    <p class="mt-6 text-sm text-stone-500">Cargando perfil…</p>
  {:else if error && !profile}
    <p role="alert" class="mt-6 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-900">
      {error}
    </p>
  {:else}
    {#if error}
      <p role="alert" class="mt-4 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-900">
        {error}
      </p>
    {/if}
    {#if notice}
      <p class="mt-4 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-900">
        {notice}
      </p>
    {/if}

    <div
      role="tablist"
      aria-label="Secciones del perfil"
      class="mt-6 grid grid-cols-2 gap-1 rounded-xl border border-stone-200 bg-stone-50 p-1 sm:grid-cols-4"
    >
      {#each TABS as item (item.id)}
        <button
          type="button"
          role="tab"
          id={`tab-${item.id}`}
          aria-selected={tab === item.id}
          aria-controls={`panel-${item.id}`}
          onclick={() => (tab = item.id)}
          class="rounded-lg px-2 py-2 text-xs font-medium transition sm:text-sm {tab ===
          item.id
            ? 'bg-white text-stone-900 shadow-sm'
            : 'text-stone-500 hover:text-stone-800'}"
        >
          {item.label}
        </button>
      {/each}
    </div>

    <div
      id="panel-datos"
      role="tabpanel"
      aria-labelledby="tab-datos"
      hidden={tab !== 'datos'}
      class="mt-4"
    >
      <div>
        <h2 class="text-base font-semibold text-stone-900">Datos personales</h2>
        <p class="text-sm text-stone-500">
          Lo que COROS aporte se muestra junto al dato actual para que decidas.
        </p>
      </div>

      <form
        class="mt-4 rounded-2xl border border-stone-200 bg-white p-5 shadow-sm"
        onsubmit={(event) => {
          event.preventDefault();
          void save();
        }}
      >
        <h3 class="text-sm font-semibold text-stone-900">Editar datos</h3>
        <div class="mt-4 grid gap-3 sm:grid-cols-2">
          <label class="block text-sm font-medium text-stone-700">
            Nickname
            <input
              bind:value={nickname}
              class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
            />
          </label>
          <label class="block text-sm font-medium text-stone-700">
            Altura (cm)
            <input
              bind:value={heightCm}
              inputmode="decimal"
              class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
            />
          </label>
          <label class="block text-sm font-medium text-stone-700">
            Fecha de nacimiento
            <input
              type="date"
              bind:value={birthDate}
              class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
            />
          </label>
          <label class="block text-sm font-medium text-stone-700">
            Género
            <select
              bind:value={gender}
              class="mt-1 w-full rounded-xl border border-stone-300 bg-white px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
            >
              <option value="">Sin dato</option>
              <option value="male">Masculino</option>
              <option value="female">Femenino</option>
              <option value="other">Otro</option>
            </select>
          </label>
          <label class="block text-sm font-medium text-stone-700">
            FC máxima
            <input
              bind:value={maxHr}
              inputmode="numeric"
              class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
            />
          </label>
          <label class="block text-sm font-medium text-stone-700">
            FC de reposo
            <input
              bind:value={restingHr}
              inputmode="numeric"
              class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
            />
          </label>
          <label class="block text-sm font-medium text-stone-700">
            Unidades
            <select
              bind:value={units}
              class="mt-1 w-full rounded-xl border border-stone-300 bg-white px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
            >
              <option value="metric">Métrico</option>
              <option value="imperial">Imperial</option>
            </select>
          </label>
          <label class="block text-sm font-medium text-stone-700">
            Zona horaria
            <input
              bind:value={timezone}
              class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
            />
          </label>
        </div>
        <div class="mt-4 flex flex-wrap items-center gap-2">
          <button
            type="submit"
            disabled={saving}
            class="min-h-10 whitespace-nowrap rounded-xl bg-stone-900 px-2.5 py-2 text-xs font-medium text-white transition hover:bg-stone-800 disabled:opacity-50 sm:px-4 sm:text-sm"
          >
            {saving ? 'Guardando…' : 'Guardar datos'}
          </button>
          <button
            type="button"
            onclick={() => void syncCoros()}
            disabled={importing}
            class="min-h-10 whitespace-nowrap rounded-xl border border-stone-300 bg-white px-2.5 py-2 text-xs font-medium text-stone-700 transition hover:bg-stone-50 disabled:opacity-50 sm:px-4 sm:text-sm"
          >
            {importing ? 'Consultando…' : 'Sincronizar con COROS'}
          </button>
        </div>
      </form>

      {#if proposals.length}
        <div class="mt-4 rounded-2xl border border-orange-200 bg-orange-50/60 p-4">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <h3 class="text-sm font-semibold text-stone-900">Datos de COROS</h3>
            <div class="flex items-center gap-2">
              <button
                type="button"
                onclick={() => void acceptProposal('all')}
                disabled={accepting !== null}
                class="rounded-lg bg-stone-900 px-3 py-1.5 text-xs font-medium text-white transition hover:bg-stone-800 disabled:opacity-50"
              >
                {accepting === 'all' ? 'Aplicando…' : 'Aceptar todo'}
              </button>
              <button
                type="button"
                onclick={() => (draft = null)}
                disabled={accepting !== null}
                class="rounded-lg px-2 py-1.5 text-xs font-medium text-stone-500 transition hover:text-stone-800 disabled:opacity-50"
              >
                Descartar
              </button>
            </div>
          </div>
          {#if corosSummary}
            <p class="mt-1 text-xs text-stone-500">COROS: {corosSummary}</p>
          {/if}

          <ul class="mt-3 divide-y divide-orange-200/70">
            {#each proposals as proposal (proposal.key)}
              <li class="grid gap-2 py-3 sm:grid-cols-[1fr_auto] sm:items-center">
                <div class="grid grid-cols-[minmax(0,1fr)_minmax(0,1fr)] gap-3">
                  <div>
                    <p class="text-xs font-medium uppercase tracking-wide text-stone-500">
                      {proposal.label}
                    </p>
                    <p class="mt-0.5 text-sm text-stone-500">
                      Actual: <span class="text-stone-700">{proposal.current}</span>
                    </p>
                  </div>
                  <div class="rounded-lg bg-white/70 px-2 py-1">
                    <p class="text-xs text-stone-500">COROS</p>
                    <p class="text-sm font-medium text-stone-900">
                      {proposal.incoming}
                    </p>
                  </div>
                </div>
                <button
                  type="button"
                  onclick={() => void acceptProposal(proposal.key)}
                  disabled={accepting !== null}
                  class="justify-self-start rounded-lg border border-stone-300 bg-white px-3 py-1.5 text-xs font-medium text-stone-700 transition hover:bg-stone-50 disabled:opacity-50 sm:justify-self-end"
                >
                  {accepting === proposal.key ? 'Aplicando…' : 'Aceptar'}
                </button>
              </li>
            {/each}
          </ul>
        </div>
      {/if}

      <form
        class="mt-4 rounded-2xl border border-stone-200 bg-white p-5 shadow-sm"
        aria-labelledby="training-title"
        onsubmit={(event) => {
          event.preventDefault();
          void saveTraining();
        }}
      >
        <h3 id="training-title" class="text-sm font-semibold text-stone-900">
          Preferencias de entrenamiento
        </h3>
        <p class="mt-1 text-sm text-stone-500">
          Sirven para proponer sesiones. No son un diagnóstico médico.
        </p>
        {#if !profile?.training_preferences}
          <p class="mt-3 rounded-xl bg-stone-50 px-3 py-2 text-xs text-stone-600">
            Aún no tienes preferencias. Complétalas cuando quieras; las sugerencias
            usarán tus días y tu equipo.
          </p>
        {/if}

        <fieldset class="mt-4">
          <legend class="text-sm font-medium text-stone-700">Días disponibles</legend>
          <div class="mt-2 grid grid-cols-7 gap-1.5">
            {#each WEEKDAYS as day (day.value)}
              <label
                class="flex cursor-pointer items-center justify-center rounded-lg border border-stone-300 bg-white px-1 py-2 text-xs font-medium text-stone-700 transition hover:bg-stone-50 has-[:checked]:border-stone-900 has-[:checked]:bg-stone-900 has-[:checked]:text-white focus-within:outline focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-orange-600"
              >
                <input
                  type="checkbox"
                  value={day.value}
                  bind:group={trainingWeekdays}
                  class="sr-only"
                />
                {day.label}
              </label>
            {/each}
          </div>
        </fieldset>

        <div class="mt-4 grid gap-3 sm:grid-cols-2">
          <label class="block text-sm font-medium text-stone-700">
            Duración máxima por sesión (min)
            <input
              bind:value={trainingMinutes}
              inputmode="numeric"
              placeholder="Sin límite"
              class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
            />
          </label>
        </div>

        <fieldset class="mt-4">
          <legend class="text-sm font-medium text-stone-700">Equipo disponible</legend>
          <div class="mt-2 flex flex-wrap gap-2">
            {#each EQUIPMENT as item (item.value)}
              <label
                class="cursor-pointer rounded-full border border-stone-300 bg-white px-3 py-1.5 text-xs font-medium text-stone-700 transition hover:bg-stone-50 has-[:checked]:border-stone-900 has-[:checked]:bg-stone-900 has-[:checked]:text-white focus-within:outline focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-orange-600"
              >
                <input
                  type="checkbox"
                  value={item.value}
                  bind:group={trainingEquipment}
                  class="sr-only"
                />
                {item.label}
              </label>
            {/each}
          </div>
        </fieldset>

        <fieldset class="mt-4">
          <legend class="text-sm font-medium text-stone-700">Deportes preferidos</legend>
          <div class="mt-2 flex flex-wrap gap-2">
            {#each SPORTS as item (item.value)}
              <label
                class="cursor-pointer rounded-full border border-stone-300 bg-white px-3 py-1.5 text-xs font-medium text-stone-700 transition hover:bg-stone-50 has-[:checked]:border-stone-900 has-[:checked]:bg-stone-900 has-[:checked]:text-white focus-within:outline focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-orange-600"
              >
                <input
                  type="checkbox"
                  value={item.value}
                  bind:group={trainingSports}
                  class="sr-only"
                />
                {item.label}
              </label>
            {/each}
          </div>
        </fieldset>

        <div class="mt-4">
          <label for="training-notes" class="block text-sm font-medium text-stone-700">
            Restricciones o notas
          </label>
          <textarea
            id="training-notes"
            bind:value={trainingNotes}
            maxlength="2000"
            rows="3"
            aria-describedby="training-notes-hint"
            class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
          ></textarea>
          <p id="training-notes-hint" class="mt-1 text-xs text-stone-500">
            Texto libre y no médico, por ejemplo “evitar saltos”. {trainingNotes.length}/2000
          </p>
        </div>

        <div class="mt-4 flex flex-wrap items-center gap-3">
          <button
            type="submit"
            disabled={savingTraining}
            class="min-h-10 whitespace-nowrap rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800 disabled:opacity-50"
          >
            {savingTraining ? 'Guardando…' : 'Guardar preferencias'}
          </button>
          {#if trainingNotice}
            <p role="status" class="text-sm text-emerald-800">{trainingNotice}</p>
          {/if}
        </div>
        {#if trainingError}
          <p role="alert" class="mt-3 rounded-xl border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-900">
            {trainingError}
          </p>
        {/if}
      </form>

      <div class="mt-4 grid gap-4 lg:grid-cols-2">
        <section class="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm">
          <h3 class="text-sm font-semibold text-stone-900">Condición física</h3>
          {#if fitness}
            <p class="mt-1 text-sm text-stone-500">Último registro de COROS</p>
            <dl class="mt-3 grid grid-cols-3 gap-2">
              <div>
                <dt class="text-[11px] text-stone-500">VO2max</dt>
                <dd class="tabular text-base font-semibold text-stone-900 sm:text-lg">
                  {formatMetric(fitness.vo2max, '')}
                </dd>
              </div>
              <div>
                <dt class="text-[11px] text-stone-500">Threshold</dt>
                <dd class="tabular text-base font-semibold text-stone-900 sm:text-lg">
                  {formatPace(fitness.threshold_pace_seconds_per_km)}
                </dd>
              </div>
              <div>
                <dt class="text-[11px] text-stone-500">Nivel</dt>
                <dd class="tabular text-base font-semibold text-stone-900 sm:text-lg">
                  {formatMetric(fitness.running_level, '')}
                </dd>
              </div>
            </dl>
          {:else}
            <p class="mt-2 text-sm text-stone-500">
              Sin datos de condición física. Sincroniza con COROS.
            </p>
          {/if}
        </section>

        <section class="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm">
          <h3 class="text-sm font-semibold text-stone-900">Zonas de FC</h3>
          {#if hrZones.length}
            <div class="mt-3 grid grid-cols-5 gap-1.5">
              {#each hrZones as zone}
                <div
                  class="rounded-lg border px-1 py-2 text-center"
                  style={`border-color:${zoneColor(zone.zone)}55;background-color:${zoneColor(zone.zone)}14;`}
                  title={zone.label}
                >
                  <span
                    class="mx-auto mb-1 block h-2 w-2 rounded-full"
                    style={`background-color:${zoneColor(zone.zone)}`}
                  ></span>
                  <p class="text-[11px] font-semibold text-stone-600">
                    Z{zone.zone}
                  </p>
                  <p class="tabular text-[11px] text-stone-700">
                    {zone.min_bpm}–{zone.max_bpm}
                  </p>
                </div>
              {/each}
            </div>
          {:else}
            <p class="mt-2 text-sm text-stone-500">
              Agrega tu FC máxima para calcular las zonas.
            </p>
          {/if}
        </section>
      </div>
    </div>

    <div
      id="panel-peso"
      role="tabpanel"
      aria-labelledby="tab-peso"
      hidden={tab !== 'peso'}
      class="mt-4"
    >
      <div class="flex flex-wrap items-center justify-between gap-3">
        <h2 class="text-base font-semibold text-stone-900">Peso y composición</h2>
        <button
          type="button"
          onclick={openWeightDialog}
          aria-label="Agregar medida de peso"
          title="Agregar medida de peso"
          class="flex h-10 w-10 items-center justify-center rounded-xl bg-stone-900 text-white transition hover:bg-stone-800 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-600"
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
            <path d="M12 5v14M5 12h14" />
          </svg>
        </button>
      </div>

      {#if weights.length === 0}
        <p class="mt-6 rounded-2xl border border-stone-200 bg-white px-4 py-6 text-center text-sm text-stone-500 shadow-sm">
          Sin medidas registradas.
        </p>
      {:else}
        <div class="mt-4 hidden overflow-hidden rounded-2xl border border-stone-200 bg-white shadow-sm sm:block">
          <table class="w-full text-left text-xs">
            <thead class="bg-stone-50 text-stone-500">
              <tr>
                <th class="px-3 py-2 font-medium">Fecha</th>
                <th class="px-3 py-2 font-medium">Peso</th>
                <th class="px-3 py-2 font-medium">Grasa</th>
                <th class="px-3 py-2 font-medium">Músculo</th>
                <th class="px-3 py-2 font-medium">Agua</th>
                <th class="px-3 py-2 font-medium">Hueso</th>
                <th class="px-3 py-2 font-medium">Visceral</th>
                <th class="px-3 py-2 font-medium">BMR</th>
                <th class="px-3 py-2 font-medium">Edad metab.</th>
                <th class="px-3 py-2 font-medium">Proteína</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-stone-100">
              {#each weights as row (row.id)}
                <tr class="text-stone-700">
                  <td class="whitespace-nowrap px-3 py-2">{formatDate(row.measured_on)}</td>
                  <td class="tabular px-3 py-2 font-medium text-stone-900">{formatWeight(row.weight_kg)}</td>
                  <td class="tabular px-3 py-2">{formatMetric(row.body_fat_pct, '%')}</td>
                  <td class="tabular px-3 py-2">{formatMetric(row.muscle_mass_kg, 'kg')}</td>
                  <td class="tabular px-3 py-2">{formatMetric(row.body_water_pct, '%')}</td>
                  <td class="tabular px-3 py-2">{formatMetric(row.bone_mass_kg, 'kg')}</td>
                  <td class="tabular px-3 py-2">{formatMetric(row.visceral_fat, '')}</td>
                  <td class="tabular px-3 py-2">{formatMetric(row.bmr_kcal, 'kcal')}</td>
                  <td class="tabular px-3 py-2">{formatMetric(row.metabolic_age, '')}</td>
                  <td class="tabular px-3 py-2">{formatMetric(row.protein_pct, '%')}</td>
                </tr>
              {/each}
            </tbody>
          </table>
        </div>

        <div class="mt-4 grid gap-2 sm:hidden">
          {#each weights as row (row.id)}
            <article class="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
              <div class="flex items-baseline justify-between gap-3">
                <p class="text-sm font-medium text-stone-900">{formatDate(row.measured_on)}</p>
                <p class="tabular text-lg font-semibold text-stone-900">{formatWeight(row.weight_kg)}</p>
              </div>
              {#if row.body_fat_pct != null || row.muscle_mass_kg != null || row.body_water_pct != null || row.bone_mass_kg != null || row.visceral_fat != null || row.bmr_kcal != null || row.metabolic_age != null || row.protein_pct != null}
                <dl class="mt-3 grid grid-cols-2 gap-x-3 gap-y-1.5 text-xs">
                  {#if row.body_fat_pct != null}
                    <div class="flex justify-between gap-2"><dt class="text-stone-500">Grasa</dt><dd class="tabular text-stone-800">{formatMetric(row.body_fat_pct, '%')}</dd></div>
                  {/if}
                  {#if row.muscle_mass_kg != null}
                    <div class="flex justify-between gap-2"><dt class="text-stone-500">Músculo</dt><dd class="tabular text-stone-800">{formatMetric(row.muscle_mass_kg, 'kg')}</dd></div>
                  {/if}
                  {#if row.body_water_pct != null}
                    <div class="flex justify-between gap-2"><dt class="text-stone-500">Agua</dt><dd class="tabular text-stone-800">{formatMetric(row.body_water_pct, '%')}</dd></div>
                  {/if}
                  {#if row.bone_mass_kg != null}
                    <div class="flex justify-between gap-2"><dt class="text-stone-500">Hueso</dt><dd class="tabular text-stone-800">{formatMetric(row.bone_mass_kg, 'kg')}</dd></div>
                  {/if}
                  {#if row.visceral_fat != null}
                    <div class="flex justify-between gap-2"><dt class="text-stone-500">Visceral</dt><dd class="tabular text-stone-800">{formatMetric(row.visceral_fat, '')}</dd></div>
                  {/if}
                  {#if row.bmr_kcal != null}
                    <div class="flex justify-between gap-2"><dt class="text-stone-500">BMR</dt><dd class="tabular text-stone-800">{formatMetric(row.bmr_kcal, 'kcal')}</dd></div>
                  {/if}
                  {#if row.metabolic_age != null}
                    <div class="flex justify-between gap-2"><dt class="text-stone-500">Edad metab.</dt><dd class="tabular text-stone-800">{formatMetric(row.metabolic_age, '')}</dd></div>
                  {/if}
                  {#if row.protein_pct != null}
                    <div class="flex justify-between gap-2"><dt class="text-stone-500">Proteína</dt><dd class="tabular text-stone-800">{formatMetric(row.protein_pct, '%')}</dd></div>
                  {/if}
                </dl>
              {/if}
              {#if row.notes}
                <p class="mt-2 text-xs text-stone-500">{row.notes}</p>
              {/if}
            </article>
          {/each}
        </div>
      {/if}
    </div>

    <div
      id="panel-salud"
      role="tabpanel"
      aria-labelledby="tab-salud"
      hidden={tab !== 'salud'}
      class="mt-4"
    >
      <div class="flex flex-wrap items-baseline justify-between gap-2">
        <div>
          <h2 class="text-base font-semibold text-stone-900">Sueño, HRV y FC</h2>
          <p class="mt-1 text-sm text-stone-500">
            Los últimos registros diarios de COROS.
          </p>
        </div>
        <p class="text-xs text-stone-500">
          {healthItems.length} de {healthTotal}
        </p>
      </div>

      {#if healthItems.length === 0}
        <p class="mt-6 rounded-2xl border border-stone-200 bg-white px-4 py-6 text-center text-sm text-stone-500 shadow-sm">
          Sin datos de salud sincronizados. Usa Sincronizar en el menú de usuario
          para traerlos desde COROS.
        </p>
      {:else}
        <div class="mt-4 grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-5">
          {#each healthItems as row (row.date)}
            <article class="rounded-xl border border-stone-200 bg-white p-3 shadow-sm">
              <p class="text-xs font-medium text-stone-500">{formatDate(row.date)}</p>
              <dl class="mt-2 space-y-1 text-sm">
                <div class="flex items-baseline justify-between gap-2">
                  <dt class="text-xs text-stone-500">Sueño</dt>
                  <dd class="tabular font-medium text-stone-800">
                    {formatDuration(row.sleep_total_minutes ? row.sleep_total_minutes * 60 : null)}
                  </dd>
                </div>
                <div class="flex items-baseline justify-between gap-2">
                  <dt class="text-xs text-stone-500">HRV</dt>
                  <dd class="tabular font-medium text-stone-800">{formatMetric(row.hrv_avg_ms, 'ms')}</dd>
                </div>
                <div class="flex items-baseline justify-between gap-2">
                  <dt class="text-xs text-stone-500">FC</dt>
                  <dd class="tabular font-medium text-stone-800">{formatHeartRate(row.resting_hr)}</dd>
                </div>
              </dl>
            </article>
          {/each}
        </div>

        {#if healthHasMore}
          <div class="mt-4 flex justify-center">
            <button
              type="button"
              onclick={() => void loadHealth(false)}
              disabled={loadingMoreHealth}
              class="rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50 disabled:opacity-50"
            >
              {loadingMoreHealth ? 'Cargando…' : 'Ver más'}
            </button>
          </div>
        {/if}
      {/if}
    </div>

    <div
      id="panel-predicciones"
      role="tabpanel"
      aria-labelledby="tab-predicciones"
      hidden={tab !== 'predicciones'}
      class="mt-4"
    >
      <div>
        <h2 class="text-base font-semibold text-stone-900">Predicciones</h2>
        <p class="mt-1 text-sm text-stone-500">
          Tiempos estimados por COROS a partir de tus evaluaciones.
        </p>
      </div>

      {#if predictionSnapshots.length}
        <div class="mt-4 grid gap-2 sm:hidden">
          {#each predictionSnapshots as row (row.id)}
            <article class="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
              <p class="text-sm font-medium text-stone-900">
                {formatDate(row.captured_on)}
              </p>
              <dl class="mt-3 grid grid-cols-2 gap-x-3 gap-y-2 text-sm">
                {#each PREDICTIONS as item (item.key)}
                  {#if predictionSeconds(row.predictions, item.key) != null}
                    <div class="flex justify-between gap-2">
                      <dt class="text-xs text-stone-500">{item.label}</dt>
                      <dd class="tabular font-medium text-stone-800">
                        {formatRaceTime(predictionSeconds(row.predictions, item.key))}
                      </dd>
                    </div>
                  {/if}
                {/each}
              </dl>
            </article>
          {/each}
        </div>

        <div class="mt-4 hidden overflow-hidden rounded-2xl border border-stone-200 bg-white shadow-sm sm:block">
          <table class="w-full text-left text-sm">
            <thead class="bg-stone-50 text-stone-500">
              <tr>
                <th class="px-4 py-2 font-medium">Fecha</th>
                {#each PREDICTIONS as item (item.key)}
                  <th class="px-4 py-2 font-medium">{item.label}</th>
                {/each}
              </tr>
            </thead>
            <tbody class="divide-y divide-stone-100">
              {#each predictionSnapshots as row (row.id)}
                <tr class="text-stone-700">
                  <td class="whitespace-nowrap px-4 py-2">
                    {formatDate(row.captured_on)}
                  </td>
                  {#each PREDICTIONS as item (item.key)}
                    <td class="tabular px-4 py-2">
                      {formatRaceTime(predictionSeconds(row.predictions, item.key))}
                    </td>
                  {/each}
                </tr>
              {/each}
            </tbody>
          </table>
        </div>
      {:else}
        <p class="mt-6 rounded-2xl border border-stone-200 bg-white px-4 py-6 text-center text-sm text-stone-500 shadow-sm">
          Sin predicciones guardadas. Sincroniza con COROS desde Datos para
          traerlas.
        </p>
      {/if}
    </div>
  {/if}
</div>

<dialog
  bind:this={weightDialog}
  aria-labelledby="weight-dialog-title"
  class="max-h-[90vh] w-[min(92vw,36rem)] overflow-y-auto rounded-2xl border border-stone-200 bg-white p-0 text-stone-900 shadow-xl backdrop:bg-stone-900/40"
>
  <form
    class="p-5"
    onsubmit={(event) => {
      event.preventDefault();
      void addWeightEntry();
    }}
  >
    <div class="flex items-start justify-between gap-3">
      <div>
        <h2 id="weight-dialog-title" class="text-base font-semibold text-stone-900">Nueva medida</h2>
        <p class="text-sm text-stone-500">
          Datos de báscula de bioimpedancia.
        </p>
      </div>
      <button
        type="button"
        onclick={closeWeightDialog}
        aria-label="Cerrar"
        class="rounded-lg p-1 text-stone-400 transition hover:text-stone-700"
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
        Fecha
        <input
          type="date"
          bind:value={weightDate}
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700">
        Peso (kg)
        <input
          bind:value={weightKg}
          inputmode="decimal"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700">
        Grasa corporal (%)
        <input
          bind:value={bodyFat}
          inputmode="decimal"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700">
        Masa muscular (kg)
        <input
          bind:value={muscleMass}
          inputmode="decimal"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700">
        Agua corporal (%)
        <input
          bind:value={bodyWater}
          inputmode="decimal"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700">
        Masa ósea (kg)
        <input
          bind:value={boneMass}
          inputmode="decimal"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700">
        Grasa visceral
        <input
          bind:value={visceralFat}
          inputmode="numeric"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700">
        BMR (kcal)
        <input
          bind:value={bmr}
          inputmode="numeric"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700">
        Edad metabólica
        <input
          bind:value={metabolicAge}
          inputmode="numeric"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700">
        Proteína (%)
        <input
          bind:value={protein}
          inputmode="decimal"
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
      <label class="block text-sm font-medium text-stone-700 sm:col-span-2">
        Notas
        <input
          bind:value={weightNotes}
          class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
        />
      </label>
    </div>

    <div class="sticky bottom-0 -mx-5 -mb-5 mt-5 border-t border-stone-100 bg-white px-5 py-4">
      {#if weightError}
        <p role="alert" class="mb-3 rounded-xl border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-900">
          {weightError}
        </p>
      {/if}
      <div class="flex justify-end gap-2">
        <button
          type="button"
          onclick={closeWeightDialog}
          class="rounded-xl px-3 py-2 text-sm font-medium text-stone-600 transition hover:text-stone-900"
        >
          Cancelar
        </button>
        <button
          type="submit"
          disabled={addingWeight}
          class="rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800 disabled:opacity-50"
        >
          {addingWeight ? 'Guardando…' : 'Guardar medida'}
        </button>
      </div>
    </div>
  </form>
</dialog>
