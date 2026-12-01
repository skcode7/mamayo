const DAY_FORMATTER = new Intl.DateTimeFormat('es-EC', {
  day: 'numeric',
  month: 'short',
  year: 'numeric'
});

const SHORT_DATE_FORMATTER = new Intl.DateTimeFormat('es-EC', {
  day: 'numeric',
  month: 'short'
});

const DATE_TIME_FORMATTER = new Intl.DateTimeFormat('es-EC', {
  day: 'numeric',
  month: 'short',
  hour: '2-digit',
  minute: '2-digit'
});

export const EMPTY = '—';

export function formatDistance(meters: number | null | undefined): string {
  if (meters == null) return EMPTY;
  if (meters === 0) return '0 km';
  if (meters < 1000) return `${Math.round(meters)} m`;
  const kilometers = meters / 1000;
  const digits = kilometers >= 100 ? 0 : 1;
  return `${kilometers.toLocaleString('es-EC', {
    minimumFractionDigits: 0,
    maximumFractionDigits: digits
  })} km`;
}

export function formatDuration(seconds: number | null | undefined): string {
  if (seconds == null) return EMPTY;
  if (seconds < 60) return `${Math.round(seconds)} s`;
  const minutes = Math.round(seconds / 60);
  if (minutes < 60) return `${minutes} min`;
  const hours = Math.floor(minutes / 60);
  const rest = minutes % 60;
  return rest ? `${hours} h ${rest} min` : `${hours} h`;
}

export function formatPace(
  secondsPerKm: number | null | undefined
): string {
  if (secondsPerKm == null) return EMPTY;
  const minutes = Math.floor(secondsPerKm / 60);
  const seconds = Math.round(secondsPerKm % 60)
    .toString()
    .padStart(2, '0');
  return `${minutes}:${seconds} /km`;
}

export function formatHeartRate(value: number | null | undefined): string {
  return value == null ? EMPTY : `${Math.round(value)} ppm`;
}

export function formatMetric(
  value: number | null | undefined,
  unit: string
): string {
  return value == null ? EMPTY : `${Math.round(value)} ${unit}`;
}

export function formatPercent(value: number | null | undefined): string {
  return value == null ? EMPTY : `${Math.round(value)}%`;
}

export function formatDate(value: string | null | undefined): string {
  if (!value) return EMPTY;
  const date = value.includes('T')
    ? new Date(value)
    : new Date(`${value}T12:00:00`);
  return Number.isNaN(date.getTime()) ? EMPTY : DAY_FORMATTER.format(date);
}

export function formatShortDate(value: string | null | undefined): string {
  if (!value) return EMPTY;
  const date = value.includes('T')
    ? new Date(value)
    : new Date(`${value}T12:00:00`);
  return Number.isNaN(date.getTime())
    ? EMPTY
    : SHORT_DATE_FORMATTER.format(date);
}

export function formatDateTime(value: string | null | undefined): string {
  if (!value) return EMPTY;
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? EMPTY : DATE_TIME_FORMATTER.format(date);
}

export function formatRange(from: string, to: string): string {
  return `${formatShortDate(from)} – ${formatDate(to)}`;
}
