import { env } from '$env/dynamic/public';
import createClient from 'openapi-fetch';

import type { components, paths } from './schema';

export type DashboardSummary = components['schemas']['DashboardSummary'];
export type ActivitySummary = components['schemas']['ActivitySummary'];
export type Activity = components['schemas']['ActivityRead'];
export type ActivityPage = components['schemas']['ActivityList'];
export type ActivityUpdate = components['schemas']['ActivityUpdate'];
export type ActivityNote = components['schemas']['NoteRead'];
export type ActivityNoteList = components['schemas']['NoteList'];
export type ActivityAnalysis = components['schemas']['AnalysisRead'];
export type ScheduledWorkoutSummary =
  components['schemas']['ScheduledWorkoutSummary'];
export type CompetitionSummary = components['schemas']['CompetitionSummary'];
export type Competition = components['schemas']['CompetitionRead'];
export type CompetitionPage = components['schemas']['CompetitionList'];
export type WeeklyGoal = components['schemas']['WeeklyGoalRead'];
export type SyncResult = components['schemas']['SyncRead'];
export type ManualSyncResult = components['schemas']['ManualSyncRead'];
export type AuthStatus = components['schemas']['AuthStatusRead'];
export type AuthSession = components['schemas']['AuthSessionRead'];

export const apiBaseUrl = (
  env.PUBLIC_API_URL || 'http://localhost:8000'
).replace(/\/$/, '');

const client = createClient<paths>({
  baseUrl: apiBaseUrl,
  credentials: 'include'
});

client.use({
  onResponse({ response }) {
    if (
      response.status === 401 &&
      typeof window !== 'undefined' &&
      !new URL(response.url).pathname.startsWith('/auth/')
    ) {
      window.dispatchEvent(new CustomEvent('mamayo:unauthorized'));
    }
  }
});

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

export async function fetchAuthStatus(): Promise<AuthStatus> {
  const { data, error, response } = await client.GET('/auth/status');
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo consultar el estado de la sesión.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function setupAuth(
  email: string,
  setupToken: string
): Promise<string> {
  const { data, error, response } = await client.POST('/auth/setup', {
    body: { email, setup_token: setupToken }
  });
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo configurar el acceso.'),
      response.status
    );
  }
  return data?.message ?? 'Código enviado.';
}

export async function requestAuthCode(): Promise<string> {
  const { data, error, response } = await client.POST('/auth/request-code');
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo enviar el código.'),
      response.status
    );
  }
  return data?.message ?? 'Código enviado.';
}

export async function verifyAuthCode(code: number): Promise<AuthSession> {
  const { data, error, response } = await client.POST('/auth/verify', {
    body: { code }
  });
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'El código no es válido.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function fetchAuthSession(): Promise<AuthSession> {
  const { data, error, response } = await client.GET('/auth/session');
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'Sesión requerida.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function logoutAuth(): Promise<void> {
  const { error, response } = await client.POST('/auth/logout');
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo cerrar la sesión.'),
      response.status
    );
  }
}

export async function fetchDashboardSummary(
  days: number
): Promise<DashboardSummary> {
  const { data, response } = await client.GET('/dashboard/summary', {
    params: { query: { days } }
  });

  if (!response.ok) {
    throw new ApiError(
      `La API respondió ${response.status}. Revisa que esté disponible en ${apiBaseUrl}.`,
      response.status
    );
  }
  if (!data) {
    throw new ApiError(
      'La API devolvió una respuesta vacía.',
      response.status
    );
  }
  return data;
}

export async function fetchCompetitions(
  limit: number,
  offset: number
): Promise<CompetitionPage> {
  const { data, response } = await client.GET('/competitions', {
    params: { query: { limit, offset } }
  });

  if (!response.ok) {
    throw new ApiError(
      `La API respondió ${response.status}. Revisa que esté disponible en ${apiBaseUrl}.`,
      response.status
    );
  }
  if (!data) {
    throw new ApiError(
      'La API devolvió una respuesta vacía.',
      response.status
    );
  }
  return data;
}

export async function fetchActivities(
  limit: number,
  offset: number
): Promise<ActivityPage> {
  const { data, response } = await client.GET('/activities', {
    params: { query: { limit, offset } }
  });

  if (!response.ok) {
    throw new ApiError(
      `La API respondió ${response.status}. Revisa que esté disponible en ${apiBaseUrl}.`,
      response.status
    );
  }
  if (!data) {
    throw new ApiError(
      'La API devolvió una respuesta vacía.',
      response.status
    );
  }
  return data;
}

export async function updateActivity(
  activityId: number,
  body: ActivityUpdate
): Promise<Activity> {
  const { data, response } = await client.PATCH('/activities/{activity_id}', {
    params: { path: { activity_id: activityId } },
    body
  });

  if (!response.ok) {
    throw new ApiError(
      `La API respondió ${response.status}. Revisa los datos e intenta de nuevo.`,
      response.status
    );
  }
  if (!data) {
    throw new ApiError(
      'La API devolvió una respuesta vacía.',
      response.status
    );
  }
  return data;
}

export async function deleteActivity(activityId: number): Promise<void> {
  const { response } = await client.DELETE('/activities/{activity_id}', {
    params: { path: { activity_id: activityId } }
  });

  if (!response.ok) {
    throw new ApiError(
      `La API respondió ${response.status}. Revisa la actividad e intenta de nuevo.`,
      response.status
    );
  }
}

export async function fetchNotes(
  activityId: number
): Promise<ActivityNoteList> {
  const { data, response } = await client.GET(
    '/activities/{activity_id}/notes',
    { params: { path: { activity_id: activityId } } }
  );
  if (!response.ok) {
    throw new ApiError(
      `La API respondió ${response.status}. Revisa la actividad e intenta de nuevo.`,
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function createNote(
  activityId: number,
  content: string
): Promise<ActivityNote> {
  const { data, response } = await client.POST(
    '/activities/{activity_id}/notes',
    {
      params: { path: { activity_id: activityId } },
      body: { content }
    }
  );
  if (!response.ok) {
    throw new ApiError(
      `La API respondió ${response.status}. Revisa la nota e intenta de nuevo.`,
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function updateNote(
  activityId: number,
  noteId: number,
  content: string
): Promise<ActivityNote> {
  const { data, response } = await client.PATCH(
    '/activities/{activity_id}/notes/{note_id}',
    {
      params: { path: { activity_id: activityId, note_id: noteId } },
      body: { content }
    }
  );
  if (!response.ok) {
    throw new ApiError(
      `La API respondió ${response.status}. Revisa la nota e intenta de nuevo.`,
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function deleteNote(
  activityId: number,
  noteId: number
): Promise<void> {
  const { response } = await client.DELETE(
    '/activities/{activity_id}/notes/{note_id}',
    {
      params: { path: { activity_id: activityId, note_id: noteId } }
    }
  );
  if (!response.ok) {
    throw new ApiError(
      `La API respondió ${response.status}. Revisa la nota e intenta de nuevo.`,
      response.status
    );
  }
}

export async function fetchLatestAnalysis(
  activityId: number
): Promise<ActivityAnalysis | null> {
  const { data, response } = await client.GET(
    '/activities/{activity_id}/analysis',
    { params: { path: { activity_id: activityId } } }
  );
  if (response.status === 404) return null;
  if (!response.ok) {
    throw new ApiError(
      `La API respondió ${response.status}. Revisa la actividad e intenta de nuevo.`,
      response.status
    );
  }
  return data ?? null;
}

export async function generateAnalysis(
  activityId: number
): Promise<ActivityAnalysis> {
  const { data, response } = await client.POST(
    '/activities/{activity_id}/analysis',
    { params: { path: { activity_id: activityId } } }
  );
  if (!response.ok) {
    throw new ApiError(
      `La API respondió ${response.status}. No se pudo generar el análisis.`,
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

function errorDetail(error: unknown, fallback: string): string {
  if (error && typeof error === 'object' && 'detail' in error) {
    const detail = (error as { detail?: unknown }).detail;
    if (typeof detail === 'string') return detail;
  }
  return fallback;
}

export async function syncActivities(
  days = 7,
  includeFit = true
): Promise<SyncResult> {
  const { data, error, response } = await client.POST(
    '/integrations/coros/sync',
    { params: { query: { days, include_fit: includeFit } } }
  );

  if (!response.ok) {
    throw new ApiError(
      errorDetail(
        error,
        `La API respondió ${response.status}. No se pudo sincronizar con COROS.`
      ),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function syncAll(): Promise<ManualSyncResult> {
  const { data, error, response } = await client.POST('/sync/manual');

  if (!response.ok) {
    throw new ApiError(
      errorDetail(
        error,
        `La API respondió ${response.status}. No se pudo sincronizar con COROS.`
      ),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function saveWeeklyGoal(
  targetDistanceMeters: number
): Promise<WeeklyGoal> {
  const { data, response } = await client.PUT('/goals/weekly-running', {
    body: { target_distance_meters: targetDistanceMeters }
  });

  if (!response.ok) {
    throw new ApiError(
      `La API respondió ${response.status}. Revisa que esté disponible en ${apiBaseUrl}.`,
      response.status
    );
  }
  if (!data) {
    throw new ApiError(
      'La API devolvió una respuesta vacía.',
      response.status
    );
  }
  return data;
}
