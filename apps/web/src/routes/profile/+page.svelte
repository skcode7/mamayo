<script lang="ts">
  import { goto } from '$app/navigation';
  import { onMount } from 'svelte';

  import {
    ApiError,
    addWeight,
    fetchProfile,
    fetchProfileHistory,
    updateProfile,
    type Profile,
    type ProfileHistory
  } from '$lib/api/client';
  import { formatDate, formatDuration, formatMetric } from '$lib/format';

  let loading = $state(true);
  let saving = $state(false);
  let addingWeight = $state(false);
  let error = $state<string | null>(null);
  let notice = $state<string | null>(null);
  let profile = $state<Profile | null>(null);
  let history = $state<ProfileHistory | null>(null);

  type HrZone = {
    zone: number;
    min_bpm: number;
    max_bpm: number;
    label: string;
  };
  let hrZones = $derived(
    (profile?.hr_zones ?? []) as unknown as HrZone[]
  );

  let nickname = $state('');
  let heightCm = $state('');
  let birthDate = $state('');
  let gender = $state('');
  let timezone = $state('America/Guayaquil');
  let units = $state('metric');
  let maxHr = $state('');
  let restingHr = $state('');

  let weightDate = $state(new Date().toISOString().slice(0, 10));
  let weightKg = $state('');
  let bodyFat = $state('');
  let weightNotes = $state('');

  function messageFor(cause: unknown): string {
    return cause instanceof ApiError
      ? cause.message
      : 'No se pudo conectar con la API.';
  }

  function formatWeight(value: number | null | undefined): string {
    return value == null
      ? '—'
      : `${value.toFixed(1).replace('.', ',')} kg`;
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

  async function load() {
    loading = true;
    error = null;
    try {
      const row = await fetchProfile();
      if (row.onboarding_required) {
        await goto('/onboarding', { replaceState: true });
        return;
      }
      fill(row);
      history = await fetchProfileHistory(90);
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
        height_cm: heightCm ? Number(heightCm) : null,
        birth_date: birthDate || null,
        gender: gender || null,
        timezone,
        units,
        max_hr: maxHr ? Number(maxHr) : null,
        resting_hr: restingHr ? Number(restingHr) : null
      });
      fill(row);
      notice = 'Perfil guardado.';
    } catch (cause) {
      error = messageFor(cause);
    } finally {
      saving = false;
    }
  }

  async function addWeightEntry() {
    if (addingWeight) return;
    const weight = Number(weightKg.replace(',', '.'));
    if (!Number.isFinite(weight) || weight <= 0) {
      error = 'Ingresa un peso mayor que cero.';
      return;
    }
    addingWeight = true;
    error = null;
    notice = null;
    try {
      await addWeight({
        measured_on: weightDate,
        weight_kg: weight,
        body_fat_pct: bodyFat ? Number(bodyFat.replace(',', '.')) : null,
        notes: weightNotes.trim() || null
      });
      weightKg = '';
      bodyFat = '';
      weightNotes = '';
      const [row, nextHistory] = await Promise.all([
        fetchProfile(),
        fetchProfileHistory(90)
      ]);
      fill(row);
      history = nextHistory;
      notice = 'Peso registrado.';
    } catch (cause) {
      error = messageFor(cause);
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

<div class="mx-auto min-h-screen max-w-3xl px-4 py-8">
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

    <form
      class="mt-6 rounded-2xl border border-stone-200 bg-white p-5 shadow-sm"
      onsubmit={(event) => {
        event.preventDefault();
        void save();
      }}
    >
      <h2 class="text-base font-semibold text-stone-900">Datos</h2>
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
      <button
        type="submit"
        disabled={saving}
        class="mt-4 rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800 disabled:opacity-50"
      >
        {saving ? 'Guardando…' : 'Guardar perfil'}
      </button>
    </form>

    <section class="mt-6 rounded-2xl border border-stone-200 bg-white p-5 shadow-sm">
      <h2 class="text-base font-semibold text-stone-900">Peso</h2>
      <p class="mt-1 text-sm text-stone-500">
        Actual:
        <span class="font-medium text-stone-800">
          {formatWeight(profile?.current_weight_kg)}
        </span>
      </p>
      <form
        class="mt-4 grid gap-3 sm:grid-cols-2"
        onsubmit={(event) => {
          event.preventDefault();
          void addWeightEntry();
        }}
      >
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
          Notas
          <input
            bind:value={weightNotes}
            class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
          />
        </label>
        <div class="sm:col-span-2">
          <button
            type="submit"
            disabled={addingWeight}
            class="rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 hover:bg-stone-50 disabled:opacity-50"
          >
            {addingWeight ? 'Guardando…' : 'Agregar peso'}
          </button>
        </div>
      </form>
    </section>

    {#if hrZones.length}
      <section class="mt-6 rounded-2xl border border-stone-200 bg-white p-5 shadow-sm">
        <h2 class="text-base font-semibold text-stone-900">Zonas de FC</h2>
        <div class="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-5">
          {#each hrZones as zone}
            <div class="rounded-lg bg-stone-50 px-2 py-2 text-center">
              <p class="text-xs font-semibold text-stone-500">
                Z{zone.zone}
              </p>
              <p class="tabular text-xs text-stone-700">
                {zone.min_bpm}–{zone.max_bpm}
              </p>
              <p class="text-[10px] text-stone-400">{zone.label}</p>
            </div>
          {/each}
        </div>
      </section>
    {/if}

    {#if history}
      <section class="mt-6 grid gap-6 lg:grid-cols-2">
        <div class="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm">
          <h2 class="text-base font-semibold text-stone-900">Historial de peso</h2>
          {#if history.weights.length}
            <ul class="mt-3 divide-y divide-stone-100">
              {#each history.weights as row (row.id)}
                <li class="flex items-center justify-between gap-3 py-2 text-sm">
                  <span class="text-stone-500">{formatDate(row.measured_on)}</span>
                  <span class="tabular font-medium text-stone-800">
                    {formatWeight(row.weight_kg)}
                  </span>
                </li>
              {/each}
            </ul>
          {:else}
            <p class="mt-3 text-sm text-stone-500">Sin registros de peso.</p>
          {/if}
        </div>

        <div class="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm">
          <h2 class="text-base font-semibold text-stone-900">Sueño, HRV y FC</h2>
          {#if history.health.length}
            <ul class="mt-3 divide-y divide-stone-100">
              {#each history.health as row (row.date)}
                <li class="py-2 text-sm">
                  <p class="text-stone-500">{formatDate(row.date)}</p>
                  <p class="tabular text-stone-800">
                    Sueño {formatDuration(row.sleep_total_minutes ? row.sleep_total_minutes * 60 : null)}
                    · HRV {formatMetric(row.hrv_avg_ms, 'ms')}
                    · FC reposo {formatMetric(row.resting_hr, 'ppm')}
                  </p>
                </li>
              {/each}
            </ul>
          {:else}
            <p class="mt-3 text-sm text-stone-500">Sin datos de salud.</p>
          {/if}
        </div>
      </section>

      <section class="mt-6 rounded-2xl border border-stone-200 bg-white p-5 shadow-sm">
        <h2 class="text-base font-semibold text-stone-900">Condición física</h2>
        {#if history.fitness.length}
          <div class="mt-3 space-y-2">
            {#each history.fitness as row (row.id)}
              <div class="rounded-xl bg-stone-50 px-3 py-2 text-sm">
                <p class="text-stone-500">{formatDate(row.captured_on)}</p>
                <p class="tabular text-stone-800">
                  VO2max {formatMetric(row.vo2max, '')}
                  · Threshold {formatMetric(row.threshold_pace_seconds_per_km, 's/km')}
                </p>
              </div>
            {/each}
          </div>
        {:else}
          <p class="mt-3 text-sm text-stone-500">Sin snapshots de condición física.</p>
        {/if}
      </section>
    {/if}
  {/if}
</div>
