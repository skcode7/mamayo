export const COROS_DASHBOARD_URL =
  'https://t.coros.com/admin/views/dash-board';
export const COROS_SCHEDULE_URL = 'https://t.coros.com/admin/views/schedule';

export const RUNNING_SPORT_TYPES = new Set([100, 101, 102, 103, 104, 105]);
export const SLEEP_LOW_MINUTES = 420;
export const HRV_LOW_MS = 50;

const SPORT_LABELS: Record<number, string> = {
  1: 'Running',
  2: 'Cycling',
  3: 'Swimming',
  4: 'Strength',
  5: 'Trail running',
  100: 'Running',
  400: 'Gym cardio',
  402: 'Strength'
};

export function scheduledWorkoutLabel(
  name: string | null | undefined,
  sportType: number | null | undefined
): string {
  const trimmed = name?.trim();
  if (trimmed && !/^P\d+$/i.test(trimmed)) {
    return trimmed;
  }
  if (sportType != null && SPORT_LABELS[sportType]) {
    return SPORT_LABELS[sportType];
  }
  return 'Entrenamiento';
}

type SportBreakdown = {
  sport_type: number;
  distance_meters: number;
};

export function runningDistance(bySport: SportBreakdown[]): number {
  return bySport
    .filter((sport) => RUNNING_SPORT_TYPES.has(sport.sport_type))
    .reduce((total, sport) => total + sport.distance_meters, 0);
}
