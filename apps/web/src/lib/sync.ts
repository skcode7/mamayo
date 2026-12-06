import type { ManualSyncResult, SyncResult } from '$lib/api/client';

export type SyncTone = 'success' | 'warning' | 'error';

export type SyncPresentation = {
  tone: SyncTone;
  text: string;
};

const SCOPE_LABELS: Record<string, string> = {
  activities: 'Actividades',
  health: 'Salud',
  plans: 'Planes'
};

function joinWarnings(warnings: string[] | null | undefined): string {
  return warnings?.length ? warnings.join(' ') : '';
}

function scopeSummary(name: string, scope: ManualSyncResult['scopes'][string]): string {
  const label = SCOPE_LABELS[name] ?? name;
  if (scope.status === 'failed') {
    return `${label}: ${scope.error ?? 'falló'}`;
  }

  const run = scope.run;
  if (!run) {
    return `${label}: ${scope.status}`;
  }
  if (name === 'activities') {
    return `${label}: ${run.created} nuevas, ${run.updated} actualizadas`;
  }
  return `${label}: ${run.found} registros`;
}

function manualWarnings(result: ManualSyncResult): string {
  const warnings = Object.values(result.scopes).flatMap(
    (scope) => scope.run?.warnings ?? []
  );
  return joinWarnings(warnings);
}

export function presentManualSync(result: ManualSyncResult): SyncPresentation {
  const summaries = Object.entries(result.scopes).map(([name, scope]) =>
    scopeSummary(name, scope)
  );
  const warnings = manualWarnings(result);
  const hasWarnings = result.status !== 'failed' && warnings.length > 0;

  if (result.status === 'failed') {
    return {
      tone: 'error',
      text: `No se pudo completar la sincronización. ${summaries.join(' · ')}`
    };
  }

  const prefix =
    result.status === 'partial'
      ? 'Sincronización parcial.'
      : 'Sincronización completa.';
  const text = [prefix, `${summaries.join(' · ')}.`, warnings]
    .filter(Boolean)
    .join(' ');

  return {
    tone: result.status === 'partial' || hasWarnings ? 'warning' : 'success',
    text
  };
}

export function presentActivitySync(result: SyncResult): SyncPresentation {
  const warnings = joinWarnings(result.warnings);
  const tone: SyncTone = warnings ? 'warning' : 'success';

  if (result.found === 0) {
    return {
      tone,
      text: [
        'COROS no devolvió actividades en los últimos 7 días.',
        warnings
      ]
        .filter(Boolean)
        .join(' ')
    };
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
      ? `${result.files_downloaded} FIT ${
          result.files_downloaded === 1 ? 'descargado' : 'descargados'
        }`
      : '';
  const failed =
    result.files_failed > 0
      ? `${result.files_failed} FIT ${
          result.files_failed === 1 ? 'fallido' : 'fallidos'
        }`
      : '';

  const summary = [created, updated, fit, failed].filter(Boolean).join('; ');
  return {
    tone,
    text: [`${summary}.`, warnings].filter(Boolean).join(' ')
  };
}

export function presentSyncError(message?: string): SyncPresentation {
  return {
    tone: 'error',
    text:
      message?.trim() ||
      'No se pudo completar la sincronización. Intenta de nuevo.'
  };
}
