<script lang="ts">
  import { goto } from '$app/navigation';
  import { onMount } from 'svelte';

  import {
    ApiError,
    fetchAuthStatus,
    requestAuthCode,
    setupAuth,
    verifyAuthCode
  } from '$lib/api/client';

  type Step = 'loading' | 'setup' | 'request' | 'code' | 'error';

  let step = $state<Step>('loading');
  let email = $state('');
  let setupToken = $state('');
  let code = $state('');
  let busy = $state(false);
  let error = $state<string | null>(null);
  let notice = $state<string | null>(null);
  let next = '/';

  function messageFor(cause: unknown): string {
    return cause instanceof ApiError
      ? cause.message
      : 'No se pudo conectar con la API.';
  }

  async function loadStatus() {
    step = 'loading';
    error = null;
    try {
      const result = await fetchAuthStatus();
      if (result.authenticated) {
        await goto(next, { replaceState: true });
        return;
      }
      step = result.setup_required ? 'setup' : 'request';
    } catch (cause) {
      error = messageFor(cause);
      step = 'error';
    }
  }

  async function submitSetup() {
    if (busy) return;
    busy = true;
    error = null;
    try {
      notice = await setupAuth(email, setupToken);
      step = 'code';
    } catch (cause) {
      error = messageFor(cause);
    } finally {
      busy = false;
    }
  }

  async function sendCode() {
    if (busy) return;
    busy = true;
    error = null;
    try {
      notice = await requestAuthCode();
      step = 'code';
    } catch (cause) {
      error = messageFor(cause);
    } finally {
      busy = false;
    }
  }

  async function submitCode() {
    if (busy || code.length !== 6) return;
    busy = true;
    error = null;
    try {
      await verifyAuthCode(Number(code));
      await goto(next, { replaceState: true });
    } catch (cause) {
      error = messageFor(cause);
    } finally {
      busy = false;
    }
  }

  function onCodeInput(event: Event) {
    const value = (event.target as HTMLInputElement).value;
    code = value.replace(/\D/g, '').slice(0, 6);
  }

  onMount(() => {
    const params = new URLSearchParams(window.location.search);
    next = params.get('next') || '/';
    void loadStatus();
  });
</script>

<svelte:head>
  <title>Mamayo · Acceso</title>
</svelte:head>

<div class="flex min-h-screen items-center justify-center px-4 py-10">
  <main class="w-full max-w-md">
    <p class="text-xs font-semibold uppercase tracking-[0.2em] text-orange-600">
      Mamayo
    </p>
    <h1 class="mt-1 text-2xl font-semibold tracking-tight text-stone-900">
      Acceso
    </h1>
    <p class="mt-2 text-sm text-stone-500">
      Entra con un código de un solo uso enviado a tu email.
    </p>

    <section
      class="mt-6 rounded-2xl border border-stone-200 bg-white p-5 shadow-sm"
      aria-live="polite"
    >
      {#if step === 'loading'}
        <p class="text-sm text-stone-500">Comprobando sesión…</p>
      {:else if step === 'error'}
        <p class="text-sm text-red-700">{error}</p>
        <button
          type="button"
          onclick={() => void loadStatus()}
          class="mt-4 rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 hover:bg-stone-50"
        >
          Reintentar
        </button>
      {:else if step === 'setup'}
        <p class="text-sm text-stone-600">
          Es el primer acceso. Configura el email del dueño y el token de instalación.
        </p>
        <form
          class="mt-4 space-y-3"
          onsubmit={(event) => {
            event.preventDefault();
            void submitSetup();
          }}
        >
          <label for="auth-email" class="block text-sm font-medium text-stone-700">
            Email
            <input
              id="auth-email"
              type="email"
              autocomplete="email"
              bind:value={email}
              class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
            />
          </label>
          <label for="setup-token" class="block text-sm font-medium text-stone-700">
            Token de configuración
            <input
              id="setup-token"
              type="password"
              bind:value={setupToken}
              class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-stone-900 outline-none focus:border-orange-500"
            />
          </label>
          {#if error}
            <p role="alert" class="text-sm text-red-700">{error}</p>
          {/if}
          <button
            type="submit"
            disabled={busy || !email || !setupToken}
            class="w-full rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {busy ? 'Enviando…' : 'Configurar y enviar código'}
          </button>
        </form>
      {:else if step === 'request'}
        <p class="text-sm text-stone-600">
          Enviaremos un código al email configurado para esta instancia.
        </p>
        {#if error}
          <p role="alert" class="mt-3 text-sm text-red-700">{error}</p>
        {/if}
        <button
          type="button"
          onclick={() => void sendCode()}
          disabled={busy}
          class="mt-4 w-full rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {busy ? 'Enviando…' : 'Enviar código'}
        </button>
      {:else if step === 'code'}
        <p class="text-sm text-stone-600">
          Revisa tu email e ingresa el código de 6 dígitos.
        </p>
        <form
          class="mt-4 space-y-3"
          onsubmit={(event) => {
            event.preventDefault();
            void submitCode();
          }}
        >
          <label for="auth-code" class="block text-sm font-medium text-stone-700">
            Código
            <input
              id="auth-code"
              type="text"
              inputmode="numeric"
              autocomplete="one-time-code"
              maxlength="6"
              value={code}
              oninput={onCodeInput}
              class="mt-1 w-full rounded-xl border border-stone-300 px-3 py-2 text-lg tracking-[0.4em] text-stone-900 outline-none focus:border-orange-500"
            />
          </label>
          {#if error}
            <p role="alert" class="text-sm text-red-700">{error}</p>
          {/if}
          {#if notice}
            <p class="text-sm text-emerald-700">{notice}</p>
          {/if}
          <button
            type="submit"
            disabled={busy || code.length !== 6}
            class="w-full rounded-xl bg-stone-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-stone-800 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {busy ? 'Validando…' : 'Entrar'}
          </button>
          <button
            type="button"
            onclick={() => void sendCode()}
            disabled={busy}
            class="w-full rounded-xl border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-700 transition hover:bg-stone-50 disabled:cursor-not-allowed disabled:opacity-50"
          >
            Reenviar código
          </button>
        </form>
      {/if}
    </section>
  </main>
</div>
