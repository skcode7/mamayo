<script lang="ts">
  import { goto } from '$app/navigation';
  import { onMount } from 'svelte';

  import {
    ApiError,
    DEFAULT_INITIAL_SYNC_DAYS,
    completeOnboarding,
    connectCoros,
    fetchProfile,
    importCorosProfile,
    syncAll,
    type FitnessInput,
    type OnboardingRequest
  } from '$lib/api/client';

  let loading = $state(true);
  let busy = $state(false);
  let importing = $state(false);
  let connecting = $state(false);
  let corosConnected = $state<boolean | null>(null);
  let error = $state<string | null>(null);
  let notice = $state<string | null>(null);
  let profileSaved = $state(false);
  let syncing = $state(false);
  let syncError = $state<string | null>(null);
  let syncStatus = $state<string | null>(null);
  let initialSyncDays = $state(String(DEFAULT_INITIAL_SYNC_DAYS));
  let email = $state<string | null>(null);
  let nickname = $state('');
  let heightCm = $state('');
  let birthDate = $state('');
  let gender = $state('');
  let timezone = $state('America/Guayaquil');
  let units = $state('metric');
  let weightKg = $state('');
  let maxHr = $state('');
  let restingHr = $state('');
  let goalKm = $state('');
  let fitness = $state<FitnessInput | null>(null);

  let zones = $derived(zonePreview(Number(maxHr)));

  function messageFor(cause: unknown): string {
    return cause instanceof ApiError
      ? cause.message
      : 'No se pudo conectar con la API.';
  }

  function parseSyncDays(): number | null {
    const value = Number(initialSyncDays);
    return Number.isInteger(value) && value >= 1 && value <= 90 ? value : null;
  }

  function zonePreview(max: number) {
    if (!Number.isFinite(max) || max < 100) return [];
    return [
      ['Z1', 0.5, 0.6],
      ['Z2', 0.6, 0.7],
      ['Z3', 0.7, 0.8],
      ['Z4', 0.8, 0.9],
      ['Z5', 0.9, 1.0]
    ].map(([zone, low, high]) => ({
      zone,
      range: `${Math.round(max * (low as number))}–${Math.round(max * (high as number))}`
    }));
  }

  async function load() {
    loading = true;
    error = null;
    corosConnected = null;
    try {
      const profile = await fetchProfile();
      if (!profile.onboarding_required) {
        await goto('/', { replaceState: true });
        return;
      }
      email = profile.email;
      nickname = profile.nickname ?? '';
      heightCm = profile.height_cm ? String(profile.height_cm) : '';
      birthDate = profile.birth_date ?? '';
      gender = profile.gender ?? '';
      timezone = profile.timezone;
      units = profile.units;
      weightKg = profile.current_weight_kg
        ? String(profile.current_weight_kg)
        : '';
      maxHr = profile.max_hr ? String(profile.max_hr) : '';
      restingHr = profile.resting_hr ? String(profile.resting_hr) : '';

      const { data: corosStatus } = await client.GET('/integrations/coros/status');
      corosConnected = corosStatus?.connected ?? false;
    } catch (cause) {
      error = messageFor(cause);
    } finally {
      loading = false;
    }
  }

  async function importCoros() {
    if (importing) return;
    importing = true;
    error = null;
    notice = null;
    try {
      const draft = await importCorosProfile();
      nickname = draft.nickname ?? nickname;
      heightCm = draft.height_cm ? String(draft.height_cm) : heightCm;
      birthDate = draft.birth_date ?? birthDate;
      gender = draft.gender ?? gender;
      weightKg = draft.weight_kg ? String(draft.weight_kg) : weightKg;
      fitness = draft.fitness ?? fitness;
      notice = 'Datos importados. Revisa y ajusta antes de guardar.';
    } catch (cause) {
      error = messageFor(cause);
    } finally {
      importing = false;
    }
  }

  async function runInitialSync(
    days = parseSyncDays() ?? DEFAULT_INITIAL_SYNC_DAYS
  ) {
    if (syncing) return;
    syncing = true;
    syncError = null;
    syncStatus = null;
    try {
      const result = await syncAll(days);
      if (result.status === 'completed') {
        await goto('/', { replaceState: true });
        return;
      }
      syncStatus =
        result.status === 'partial'
          ? 'Sincronización parcial: algunos ámbitos no se actualizaron.'
          : 'La sincronización no se completó.';
      syncError =
        'El perfil quedó guardado. Puedes reintentar o continuar al dashboard.';
    } catch (cause) {
      syncError = `El perfil quedó guardado, pero la sincronización falló: ${messageFor(cause)}`;
    } finally {
      syncing = false;
    }
  }

  async function submit() {
    if (busy || profileSaved) return;
    error = null;
    notice = null;
    const weight = Number(weightKg.replace(',', '.'));
    if (!nickname.trim() || !heightCm || !birthDate || !gender) {
      error = 'Completa nickname, altura, nacimiento y género.';
      return;
    }
    if (!Number.isFinite(weight) || weight <= 0) {
      error = 'Ingresa un peso mayor que cero.';
      return;
    }
    const syncDays = parseSyncDays();
    if (syncDays == null) {
      error = 'Elige entre 1 y 90 días para la primera sincronización.';
      return;
    }
    const goal = Number(goalKm.replace(',', '.'));
    const body: OnboardingRequest = {
      nickname: nickname.trim(),
      height_cm: Number(heightCm),
      birth_date: birthDate,
      gender,
      timezone,
      units,
      weight_kg: weight,
      max_hr: maxHr ? Number(maxHr) : null,
      resting_hr: restingHr ? Number(restingHr) : null,
      weekly_goal_target_meters:
        Number.isFinite(goal) && goal > 0 ? Math.round(goal * 1000) : null,
      fitness
    };
    busy = true;
    try {
      await completeOnboarding(body);
      profileSaved = true;
      busy = false;
      await runInitialSync(syncDays);
    } catch (cause) {
      error = messageFor(cause);
    } finally {
      busy = false;
    }
  }

  onMount(() => {
    void load();
  });
</script>

<svelte:head>
  <title>Mamayo · Onboarding</title>
</svelte:head>

<div class="mx-auto min-h-screen max-w-2xl px-4 py-8">
  <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
    Mamayo
  </p>
  <h1 class="mt-1 text-2xl font-semibold tracking-tight text-stone-900">
    Configura tu perfil
  </h1>
  <p class="mt-2 text-sm text-stone-500">
    Estos datos dan contexto al análisis y a tus próximos planes.
  </p>

  {#if loading}
    <p class="mt-6 text-sm text-stone-500">Cargando perfil…</p>
  {:else}
    {#if profileSaved}
      <section class="mt-6 rounded-2xl border border-stone-200 bg-white p-5 shadow-sm">
        <p class="text-xs font-semibold uppercase tracking-[0.18em] text-orange-600">
          Perfil guardado
        </p>
        <h2 class="mt-1 text-lg font-semibold text-stone-900">
          Primera sincronización
        </h2>
        <p class="mt-2 text-sm text-stone-500">
          Trayendo los últimos {initialSyncDays} días de COROS. Esto puede tardar unos
          minutos.
        </p>

        {#if syncing}
          <p role="status" class="mt-4 rounded-xl border border-stone-200 bg-stone-50 px-4 py-3 text-sm text-stone-700">
            Sincronizando actividades, salud y planes…
          </p>
        {/if}
        {#if syncStatus}
          <p class="mt-4 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900">
            {syncStatus}
          </p>
        {/if}
        {#if syncError}
          <p role="alert" class="mt-4 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-900">
            {syncError}
          </p>
        {/if}

        {#if !syncing}
          <div class="mt-4 flex flex-wrap gap-2">
            <button
              type="button"
              onclick={() => void runInitialSync()}
              class="rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800"
            >
              Reintentar sincronización
            </button>
            <button
              type="button"
              onclick={() => void goto('/', { replaceState: true })}
              class="rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50"
            >
              Continuar al dashboard
            </button>
          </div>
        {/if}
      </section>
    {:else}
      <form
        class="mt-6 space-y-5"
        onsubmit={(event) => {
          event.preventDefault();
          void submit();
        }}
      >
      <section class="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 class="text-base font-semibold text-stone-900">Datos de COROS</h2>
            <p class="text-sm text-stone-500">
              Importa altura, peso, nacimiento, género y nickname.
              <span class="block mt-1 text-xs text-stone-400">
                {corosConnected === false ? 'COROS no conectado. Conéctalo para importar.' : corosConnected === true ? 'COROS conectado.' : 'Verificando…'}
              </span>
            </p>
          </div>
          {#if corosConnected === false}
            <button
              type="button"
              onclick={() => void connectCoros()}
              disabled={connecting}
              class="rounded-xl border border-orange-300 bg-orange-50 px-3 py-2 text-sm font-medium text-orange-700 transition hover:bg-orange-100 disabled:opacity-50"
            >
              {connecting ? 'Conectando…' : 'Conectar COROS'}
            </button>
          {:else}
            <button
              type="button"
              onclick={() => void importCoros()}
              disabled={importing}
              class="rounded-xl border border-stone-300 bg-white px-3 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50 disabled:opacity-50"
            >
              {importing ? 'Importando…' : 'Importar de COROS'}
            </button>
          {/if}
        </div>

        <div class="mt-4 grid gap-3 sm:grid-cols-2">
          <label class="block text-sm font-medium text-stone-700">
            Nickname
            <input
              bind:value={nickname}
              class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
            />
          </label>
          <label class="block text-sm font-medium text-stone-700">
            Email
            <input
              value={email ?? ''}
              readonly
              class="mt-1 w-full rounded-xl border border-stone-200 bg-stone-50 px-3 py-2 text-stone-500"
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
              <option value="">Selecciona</option>
              <option value="male">Masculino</option>
              <option value="female">Femenino</option>
              <option value="other">Otro</option>
            </select>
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
        </div>
      </section>

      <section class="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm">
        <h2 class="text-base font-semibold text-stone-900">Peso y FC</h2>
        <div class="mt-4 grid gap-3 sm:grid-cols-2">
          <label class="block text-sm font-medium text-stone-700">
            Peso (kg)
            <input
              bind:value={weightKg}
              inputmode="decimal"
              class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
            />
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
            Zona horaria
            <input
              bind:value={timezone}
              class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
            />
          </label>
        </div>

        {#if zones.length}
          <div class="mt-4 grid grid-cols-5 gap-2">
            {#each zones as zone (zone.zone)}
              <div class="rounded-lg bg-stone-50 px-2 py-2 text-center">
                <p class="text-xs font-semibold text-stone-500">{zone.zone}</p>
                <p class="tabular text-xs text-stone-700">{zone.range}</p>
              </div>
            {/each}
          </div>
        {/if}
      </section>

      <section class="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm">
        <h2 class="text-base font-semibold text-stone-900">Objetivo semanal</h2>
        <label class="mt-3 block text-sm font-medium text-stone-700">
          Kilómetros por semana
          <input
            bind:value={goalKm}
            inputmode="decimal"
            class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
          />
        </label>
      </section>

      <section class="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm">
        <h2 class="text-base font-semibold text-stone-900">
          Primera sincronización
        </h2>
        <p class="mt-1 text-sm text-stone-500">
          Cuántos días hacia atrás quieres traer de COROS. Las sincronizaciones
          manuales posteriores usan 5 días.
        </p>
        <label class="mt-3 block text-sm font-medium text-stone-700">
          Días a sincronizar
          <input
            type="number"
            min="1"
            max="90"
            bind:value={initialSyncDays}
            inputmode="numeric"
            disabled={busy}
            class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500 disabled:bg-stone-50"
          />
        </label>
      </section>

      {#if error}
        <p role="alert" class="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-900">
          {error}
        </p>
      {/if}
      {#if notice}
        <p class="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-900">
          {notice}
        </p>
      {/if}

      <button
        type="submit"
        disabled={busy}
        class="w-full rounded-xl bg-stone-900 px-4 py-3 text-sm font-medium text-white transition hover:bg-stone-800 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {busy ? 'Guardando…' : 'Guardar y sincronizar'}
      </button>
      </form>
    {/if}
  </div>
