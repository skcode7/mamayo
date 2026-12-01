export const COROS_DASHBOARD_URL =
  'https://t.coros.com/admin/views/dash-board';
export const COROS_SCHEDULE_URL = 'https://t.coros.com/admin/views/schedule';
export const COROS_ACTIVITIES_URL =
  'https://t.coros.com/admin/views/activities';

export const RUNNING_SPORT_TYPES = new Set([100, 101, 102, 103, 104, 105]);
export const SLEEP_LOW_MINUTES = 420;
export const HRV_LOW_MS = 50;

type SportBreakdown = {
  sport_type: number;
  distance_meters: number;
};

export function runningDistance(bySport: SportBreakdown[]): number {
  return bySport
    .filter((sport) => RUNNING_SPORT_TYPES.has(sport.sport_type))
    .reduce((total, sport) => total + sport.distance_meters, 0);
}
