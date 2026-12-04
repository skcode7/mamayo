#!/usr/bin/env node
// Convierte CHANGELOG.md en el JSON estático que consume la PWA.
// Sin dependencias: usa solo la biblioteca estándar de Node.

import { mkdir, readFile, readdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const changelogPath = path.join(root, 'CHANGELOG.md');
const outputPath = path.join(root, 'apps', 'web', 'src', 'lib', 'changelog.generated.json');
const archivePath = path.join(root, 'openspec', 'changes', 'archive');

const SCHEMA_VERSION = 1;
const SECTIONS = new Map([
  ['Agregado', 'added'],
  ['Cambiado', 'changed'],
  ['Corregido', 'fixed'],
  ['Eliminado', 'removed'],
  ['Seguridad', 'security']
]);
const KIND_ORDER = ['added', 'changed', 'fixed', 'removed', 'security'];
const VERSION_RE = /^##\s+\[(\d+\.\d+\.\d+)\]\s+-\s+(\d{4}-\d{2}-\d{2})\s*$/;
const SECTION_RE = /^###\s+(.+?)\s*$/;
const ITEM_RE = /^-\s+(.+?)\s*$/;
const CHANGE_RE = /\s*\(`change:\s*([a-z0-9][a-z0-9-]*)`\)\.?\s*$/;
const CHANGE_HINT_RE = /\(`?change:/;

const checkOnly = process.argv.includes('--check');

class ChangelogError extends Error {}

function fail(message) {
  throw new ChangelogError(message);
}

function relative(file) {
  return path.relative(root, file);
}

function splitLines(text) {
  return text.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n').split('\n');
}

function parseDate(value, context) {
  const parsed = new Date(`${value}T00:00:00Z`);
  if (Number.isNaN(parsed.getTime()) || parsed.toISOString().slice(0, 10) !== value) {
    fail(`${context}: la fecha "${value}" no es válida. Usa YYYY-MM-DD.`);
  }
}

function compareVersions(left, right) {
  const a = left.split('.').map(Number);
  const b = right.split('.').map(Number);
  for (let index = 0; index < 3; index += 1) {
    if (a[index] !== b[index]) return a[index] - b[index];
  }
  return 0;
}

function normalizeItem(raw, context) {
  let text = raw.replace(/\s+/g, ' ').trim();
  let change = null;
  const match = text.match(CHANGE_RE);
  if (match) {
    change = match[1];
    text = text.slice(0, match.index).trimEnd();
  } else if (CHANGE_HINT_RE.test(text)) {
    fail(
      `${context}: la referencia al change no tiene el formato esperado. ` +
        'Usa (`change: nombre-del-change`) al final del ítem.'
    );
  }
  if (!text) fail(`${context}: el ítem no tiene texto.`);
  return change ? { text, change } : { text };
}

function parseChangelog(source) {
  const versions = [];
  let version = null;
  let section = null;
  let item = null;
  let started = false;

  const flushItem = () => {
    if (!item) return;
    const parsed = normalizeItem(item.parts.join(' '), item.context);
    section.items.push(parsed);
    item = null;
  };

  const flushSection = () => {
    flushItem();
    if (!section) return;
    if (!section.items.length) {
      fail(
        `${relative(changelogPath)} (versión ${version.version}): ` +
          `la sección "${section.label}" no tiene ítems.`
      );
    }
    if (version.sections.some((row) => row.kind === section.kind)) {
      fail(
        `${relative(changelogPath)} (versión ${version.version}): ` +
          `la sección "${section.label}" está repetida.`
      );
    }
    version.sections.push({ kind: section.kind, items: section.items });
    section = null;
  };

  const flushVersion = () => {
    flushSection();
    if (!version) return;
    if (!version.sections.length) {
      fail(
        `${relative(changelogPath)} (versión ${version.version}): ` +
          'la versión no tiene secciones.'
      );
    }
    const previous = versions[versions.length - 1];
    if (previous) {
      if (compareVersions(previous.version, version.version) <= 0) {
        fail(
          `${relative(changelogPath)}: la versión ${version.version} debe ser menor ` +
            `que ${previous.version} y las versiones van de más reciente a más antigua.`
        );
      }
      if (previous.date < version.date) {
        fail(
          `${relative(changelogPath)}: la versión ${version.version} tiene una fecha ` +
            `posterior a ${previous.version}; el historial debe ir de más reciente a más antiguo.`
        );
      }
    }
    versions.push(version);
    version = null;
  };

  splitLines(source).forEach((line, index) => {
    const lineNumber = index + 1;
    const context = `${relative(changelogPath)}:${lineNumber}`;
    const trimmed = line.trim();

    if (!trimmed) {
      flushItem();
      return;
    }

    const versionMatch = trimmed.match(VERSION_RE);
    if (versionMatch) {
      flushVersion();
      started = true;
      parseDate(versionMatch[2], context);
      const duplicate = versions.find((row) => row.version === versionMatch[1]);
      if (duplicate) {
        fail(`${context}: la versión ${versionMatch[1]} está duplicada.`);
      }
      version = { version: versionMatch[1], date: versionMatch[2], sections: [] };
      return;
    }

    const sectionMatch = trimmed.match(SECTION_RE);
    if (sectionMatch) {
      if (!version) {
        fail(`${context}: la sección "${sectionMatch[1]}" no pertenece a ninguna versión.`);
      }
      flushSection();
      const kind = SECTIONS.get(sectionMatch[1]);
      if (!kind) {
        fail(
          `${context}: la sección "${sectionMatch[1]}" no está permitida. ` +
            `Usa: ${[...SECTIONS.keys()].join(', ')}.`
        );
      }
      section = { kind, label: sectionMatch[1], items: [] };
      return;
    }

    if (trimmed.startsWith('#')) {
      if (!started) return;
      fail(`${context}: encabezado no permitido: "${trimmed}".`);
    }

    if (!started) return;

    const itemMatch = trimmed.match(ITEM_RE);
    if (itemMatch) {
      if (!section) {
        fail(`${context}: el ítem no pertenece a ninguna sección.`);
      }
      flushItem();
      item = { parts: [itemMatch[1]], context };
      return;
    }

    if (!section) {
      fail(`${context}: texto fuera de una sección: "${trimmed}".`);
    }
    if (!item) {
      fail(`${context}: texto sin viñeta dentro de la sección "${section.label}".`);
    }
    item.parts.push(trimmed);
  });

  flushVersion();

  if (!versions.length) {
    fail(`${relative(changelogPath)}: no se encontró ninguna versión con formato ## [x.y.z] - YYYY-MM-DD.`);
  }

  return versions;
}

function buildDocument(versions) {
  const normalized = versions.map((row) => ({
    version: row.version,
    date: row.date,
    sections: [...row.sections]
      .sort((left, right) => KIND_ORDER.indexOf(left.kind) - KIND_ORDER.indexOf(right.kind))
      .map((entry) => ({ kind: entry.kind, items: entry.items }))
  }));
  return `${JSON.stringify({ schemaVersion: SCHEMA_VERSION, versions: normalized }, null, 2)}\n`;
}

async function listedArchivedChanges(versions) {
  const referenced = new Set();
  for (const row of versions) {
    for (const entry of row.sections) {
      for (const item of entry.items) {
        if (item.change) referenced.add(item.change);
      }
    }
  }

  let directories = [];
  try {
    directories = await readdir(archivePath, { withFileTypes: true });
  } catch (cause) {
    if (cause.code === 'ENOENT') return { referenced, missing: [] };
    throw cause;
  }

  const archived = directories
    .filter((entry) => entry.isDirectory())
    .map((entry) => entry.name.replace(/^\d{4}-\d{2}-\d{2}-/, ''));

  return {
    referenced,
    missing: archived.filter((name) => !referenced.has(name)).sort()
  };
}

async function main() {
  const source = await readFile(changelogPath, 'utf8').catch((cause) => {
    if (cause.code === 'ENOENT') {
      fail(`No existe ${relative(changelogPath)}.`);
    }
    throw cause;
  });

  const versions = parseChangelog(source);
  const expected = buildDocument(versions);
  const itemCount = versions.reduce(
    (total, row) => total + row.sections.reduce((sum, entry) => sum + entry.items.length, 0),
    0
  );

  if (checkOnly) {
    const current = await readFile(outputPath, 'utf8').catch((cause) => {
      if (cause.code === 'ENOENT') return null;
      throw cause;
    });
    if (current !== expected) {
      fail(
        `${relative(outputPath)} no está al día. ` +
          'Ejecuta `pnpm changelog:build` desde apps/web y vuelve a intentarlo.'
      );
    }

    const { missing } = await listedArchivedChanges(versions);
    if (missing.length) {
      fail(
        `Faltan changes archivados en el historial: ${missing.join(', ')}. ` +
          'Agrega su entrada en CHANGELOG.md y regenera el JSON.'
      );
    }

    console.log(
      `Historial al día: ${versions.length} versiones y ${itemCount} ítems verificados.`
    );
    return;
  }

  await mkdir(path.dirname(outputPath), { recursive: true });
  await writeFile(outputPath, expected, 'utf8');
  console.log(
    `Historial generado en ${relative(outputPath)}: ` +
      `${versions.length} versiones y ${itemCount} ítems.`
  );
}

main().catch((error) => {
  if (error instanceof ChangelogError) {
    console.error(`Error: ${error.message}`);
    process.exitCode = 1;
    return;
  }
  console.error(error);
  process.exitCode = 1;
});
