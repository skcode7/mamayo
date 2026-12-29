import { env } from '$env/dynamic/public';
import createClient from 'openapi-fetch';

import type { components, paths } from './schema';

export type DashboardSummary = components['schemas']['DashboardSummary'];
export type ActivitySummary = components['schemas']['ActivitySummary'];
export type Activity = components['schemas']['ActivityRead'];
export type ActivityPage = components['schemas']['ActivityList'];
export type ActivityUpdate = components['schemas']['ActivityUpdate'];
export type TrainingSchedule = components['schemas']['ScheduleList'];
export type ScheduledWorkout = components['schemas']['ScheduledWorkoutRead'];
export type SessionComparison = components['schemas']['SessionComparisonRead'];
export type ComparisonMetric = components['schemas']['ComparisonMetricRead'];
export type ActivityNote = components['schemas']['NoteRead'];
export type ActivityNoteList = components['schemas']['NoteList'];
export type ActivityAnalysis = components['schemas']['AnalysisRead'];
export type NoteKind = 'intention' | 'feedback';
export type SessionExercise = components['schemas']['SessionExerciseRead'];
export type SessionExerciseList = components['schemas']['SessionExerciseList'];
export type ExerciseFeedback = components['schemas']['ExerciseFeedbackRead'];
export type WorkoutSuggestion = components['schemas']['WorkoutSuggestionRead'];
export type SessionDetail = components['schemas']['SessionDetailRead'];
export type SessionSegment = components['schemas']['SessionSegmentRead'];
export type HeartRateDetail = components['schemas']['HeartRateDetailRead'];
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
export type Profile = components['schemas']['ProfileRead'];
export type ProfileUpdate = components['schemas']['ProfileUpdate'];
export type OnboardingRequest = components['schemas']['OnboardingRequest'];
export type WeightCreate = components['schemas']['WeightCreate'];
export type WeightRead = components['schemas']['WeightRead'];
export type ProfileHistory = components['schemas']['HistoryRead'];
export type ProfileImport = components['schemas']['ImportRead'];
export type FitnessInput = components['schemas']['FitnessInput'];
export type FitnessRead = components['schemas']['FitnessRead'];
export type ApplyImportRequest = components['schemas']['ApplyImportRequest'];
export type HealthPage = components['schemas']['HealthPageRead'];
export type AIModel = components['schemas']['AIModelRead'];
export type AIModelCreate = components['schemas']['AIModelCreate'];
export type AIModelUpdate = components['schemas']['AIModelUpdate'];
export type TrainingPreferences = components['schemas']['TrainingPreferences'];

export const DEFAULT_MANUAL_SYNC_DAYS = 5;
export const DEFAULT_INITIAL_SYNC_DAYS = 20;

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
      const path = `${window.location.pathname}${window.location.search}`;
      if (window.location.pathname !== '/login') {
        window.location.replace(`/login?next=${encodeURIComponent(path)}`);
      }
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

export async function fetchProfile(): Promise<Profile> {
  const { data, error, response } = await client.GET('/profile');
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo cargar el perfil.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function updateProfile(body: ProfileUpdate): Promise<Profile> {
  const { data, error, response } = await client.PATCH('/profile', { body });
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo guardar el perfil.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function importCorosProfile(): Promise<ProfileImport> {
  const { data, error, response } = await client.POST('/profile/import-coros');
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo importar el perfil de COROS.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function completeOnboarding(
  body: OnboardingRequest
): Promise<Profile> {
  const { data, error, response } = await client.POST('/profile/onboarding', {
    body
  });
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo guardar el onboarding.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function applyCorosImport(
  body: ApplyImportRequest
): Promise<Profile> {
  const { data, error, response } = await client.POST('/profile/apply-import', {
    body
  });
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudieron aplicar los datos de COROS.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function fetchHealthPage(
  offset = 0,
  limit = 10
): Promise<HealthPage> {
  const { data, error, response } = await client.GET('/profile/health', {
    params: { query: { offset, limit } }
  });
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo cargar el historial de salud.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function addWeight(body: WeightCreate): Promise<WeightRead> {
  const { data, error, response } = await client.POST('/profile/weight', {
    body
  });
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo guardar el peso.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function fetchWeights(): Promise<WeightRead[]> {
  const { data, error, response } = await client.GET('/profile/weight');
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo cargar el historial de peso.'),
      response.status
    );
  }
  return data ?? [];
}

export async function fetchProfileHistory(days = 90): Promise<ProfileHistory> {
  const { data, error, response } = await client.GET('/profile/history', {
    params: { query: { days } }
  });
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo cargar el historial del perfil.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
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

export async function fetchTrainingSchedule(
  from: string,
  to: string,
  limit: number,
  offset: number
): Promise<TrainingSchedule> {
  const { data, error, response } = await client.GET('/training-schedule', {
    params: { query: { from, to, limit, offset } }
  });
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudieron cargar las sesiones planificadas.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function linkScheduledWorkoutActivity(
  workoutId: number,
  activityId: number
): Promise<ScheduledWorkout> {
  const { data, error, response } = await client.PUT(
    '/training-schedule/{scheduled_workout_id}/activity',
    {
      params: { path: { scheduled_workout_id: workoutId } },
      body: { activity_id: activityId }
    }
  );
  if (!response.ok) {
    throw new ApiError(
      errorDetail(
        error,
        response.status === 409
          ? 'Esta actividad ya está vinculada a otra sesión.'
          : 'No se pudo vincular la actividad.'
      ),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function unlinkScheduledWorkoutActivity(
  workoutId: number
): Promise<ScheduledWorkout> {
  const { data, error, response } = await client.DELETE(
    '/training-schedule/{scheduled_workout_id}/activity',
    { params: { path: { scheduled_workout_id: workoutId } } }
  );
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo quitar el vínculo.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function fetchActivity(activityId: number): Promise<Activity> {
  const { data, error, response } = await client.GET(
    '/activities/{activity_id}',
    { params: { path: { activity_id: activityId } } }
  );
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo cargar la actividad.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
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
  content: string,
  kind: 'intention' | 'feedback' = 'intention'
): Promise<ActivityNote> {
  const { data, response } = await client.POST(
    '/activities/{activity_id}/notes',
    {
      params: { path: { activity_id: activityId } },
      body: { content, kind }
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

export async function fetchSessionExercises(
  activityId: number
): Promise<SessionExerciseList> {
  const { data, error, response } = await client.GET(
    '/activities/{activity_id}/exercises',
    { params: { path: { activity_id: activityId } } }
  );
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudieron cargar los ejercicios.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function fetchWorkoutSuggestion(
  targetDate?: string
): Promise<WorkoutSuggestion | null> {
  const { data, error, response } = await client.GET('/workouts/suggestions', {
    params: { query: targetDate ? { date: targetDate } : {} }
  });
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo cargar la sugerencia.'),
      response.status
    );
  }
  return data?.suggestion ?? null;
}

export async function generateWorkoutSuggestion(
  targetDate?: string
): Promise<WorkoutSuggestion> {
  const { data, error, response } = await client.POST('/workouts/suggestions', {
    body: targetDate ? { target_date: targetDate } : {}
  });
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo generar la sugerencia.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function approveWorkoutSuggestion(
  suggestionId: number
): Promise<WorkoutSuggestion> {
  const { data, error, response } = await client.POST(
    '/workouts/suggestions/{suggestion_id}/approve',
    { params: { path: { suggestion_id: suggestionId } } }
  );
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo aprobar la sugerencia.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function dismissWorkoutSuggestion(
  suggestionId: number
): Promise<WorkoutSuggestion> {
  const { data, error, response } = await client.POST(
    '/workouts/suggestions/{suggestion_id}/dismiss',
    { params: { path: { suggestion_id: suggestionId } } }
  );
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo descartar la sugerencia.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function fetchSessionDetail(
  activityId: number
): Promise<SessionDetail> {
  const { data, error, response } = await client.GET(
    '/activities/{activity_id}/session-detail',
    { params: { path: { activity_id: activityId } } }
  );
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo cargar el detalle de la sesión.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function saveExerciseFeedback(
  activityId: number,
  exerciseKey: string,
  content: string
): Promise<ExerciseFeedback | null> {
  const { data, error, response } = await client.PUT(
    '/activities/{activity_id}/exercise-feedback/{exercise_key}',
    {
      params: {
        path: { activity_id: activityId, exercise_key: exerciseKey }
      },
      body: { content }
    }
  );
  if (response.status === 204) return null;
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo guardar la retroalimentación.'),
      response.status
    );
  }
  return data ?? null;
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

export async function syncAll(
  days = DEFAULT_MANUAL_SYNC_DAYS
): Promise<ManualSyncResult> {
  const { data, error, response } = await client.POST('/sync/manual', {
    params: { query: { days } }
  });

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

export async function fetchCorosConnected(): Promise<boolean> {
  const { data, error, response } = await client.GET(
    '/integrations/coros/status'
  );
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo consultar el estado de COROS.'),
      response.status
    );
  }
  return data?.connected === true;
}

export function connectCoros(): void {
  if (typeof window === 'undefined') return;
  // Navegación de nivel superior para que el navegador maneje el redirect OAuth
  // y COROS pueda establecer cookies de sesión correctamente.
  window.location.href = `${apiBaseUrl}/integrations/coros/authorize`;
}

export async function fetchAIModels(): Promise<AIModel[]> {
  const { data, error, response } = await client.GET('/ai/models');
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudieron cargar los modelos de IA.'),
      response.status
    );
  }
  return data?.items ?? [];
}

export async function createAIModel(body: AIModelCreate): Promise<AIModel> {
  const { data, error, response } = await client.POST('/ai/models', { body });
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo crear el modelo de IA.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function updateAIModel(
  modelId: number,
  body: AIModelUpdate
): Promise<AIModel> {
  const { data, error, response } = await client.PATCH('/ai/models/{model_id}', {
    params: { path: { model_id: modelId } },
    body
  });
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo guardar el modelo de IA.'),
      response.status
    );
  }
  if (!data) {
    throw new ApiError('La API devolvió una respuesta vacía.', response.status);
  }
  return data;
}

export async function deleteAIModel(modelId: number): Promise<void> {
  const { error, response } = await client.DELETE('/ai/models/{model_id}', {
    params: { path: { model_id: modelId } }
  });
  if (!response.ok) {
    throw new ApiError(
      errorDetail(error, 'No se pudo eliminar el modelo de IA.'),
      response.status
    );
  }
}
