import changelog from './changelog.generated.json';

export type ChangelogSectionKind =
  | 'added'
  | 'changed'
  | 'fixed'
  | 'removed'
  | 'security';

export type ChangelogItem = {
  text: string;
  change?: string;
};

export type ChangelogSection = {
  kind: ChangelogSectionKind;
  items: ChangelogItem[];
};

export type ChangelogVersion = {
  version: string;
  date: string;
  sections: ChangelogSection[];
};

export type InlineToken = {
  type: 'text' | 'code' | 'strong';
  value: string;
};

const STORAGE_KEY = 'mamayo.changelog.lastSeen';

export const SECTION_LABELS: Record<ChangelogSectionKind, string> = {
  added: 'Agregado',
  changed: 'Cambiado',
  fixed: 'Corregido',
  removed: 'Eliminado',
  security: 'Seguridad'
};

const data = changelog as unknown as { versions?: ChangelogVersion[] };

export const changelogVersions: ChangelogVersion[] = data.versions ?? [];
export const latestChangelogVersion = changelogVersions[0]?.version ?? null;

function versionParts(version: string): number[] {
  return version.split('.').map((part) => Number(part) || 0);
}

export function compareVersions(left: string, right: string): number {
  const a = versionParts(left);
  const b = versionParts(right);
  for (let index = 0; index < 3; index += 1) {
    if (a[index] !== b[index]) return a[index] - b[index];
  }
  return 0;
}

function storage(): Storage | null {
  if (typeof localStorage === 'undefined') return null;
  try {
    return localStorage;
  } catch {
    return null;
  }
}

export function hasUnreadChangelog(): boolean {
  if (!latestChangelogVersion) return false;
  const seen = storage()?.getItem(STORAGE_KEY);
  if (!seen) return true;
  return compareVersions(latestChangelogVersion, seen) > 0;
}

export function markChangelogAsSeen(): void {
  if (!latestChangelogVersion) return;
  try {
    storage()?.setItem(STORAGE_KEY, latestChangelogVersion);
  } catch {
    // El estado de leído es una comodidad: si el navegador lo bloquea, se ignora.
  }
}

export function parseInline(text: string): InlineToken[] {
  const tokens: InlineToken[] = [];
  const pattern = /(`[^`]+`|\*\*[^*]+\*\*)/g;
  let lastIndex = 0;
  let match = pattern.exec(text);

  while (match) {
    if (match.index > lastIndex) {
      tokens.push({ type: 'text', value: text.slice(lastIndex, match.index) });
    }
    const value = match[0];
    if (value.startsWith('`')) {
      tokens.push({ type: 'code', value: value.slice(1, -1) });
    } else {
      tokens.push({ type: 'strong', value: value.slice(2, -2) });
    }
    lastIndex = pattern.lastIndex;
    match = pattern.exec(text);
  }

  if (lastIndex < text.length) {
    tokens.push({ type: 'text', value: text.slice(lastIndex) });
  }
  return tokens;
}
