# Proposal

## Why

Las acciones de notas y análisis IA existen como “Próximamente”. El usuario necesita
guardar notas por actividad y generar un análisis con IA usando OpenRouter, con una
configuración de proveedor/modelo que permita cambiarlo sin reescribir la integración.

## What Changes

- Nueva tabla `ai_model_config` con proveedor, modelo, tipo de uso, URL base, estado,
  default, configuración extra y un `prompt_append` opcional para direccionar al
  modelo.
- Capa de proveedores de IA con interfaz propia y adaptador OpenRouter.
- Nueva tabla `activity_notes` y endpoints para agregar, listar, editar y borrar notas
  de texto por actividad.
- Nueva tabla `activity_analysis` y endpoints para generar y consultar el último
  análisis de una actividad.
- Prompt de análisis con los datos de la actividad y sus notas; respuesta en español
  de Ecuador, sin diagnóstico médico.
- UI: las acciones de notas e IA abren diálogos funcionales en `/activities`.
- Semilla local con un modelo de texto con descuento de OpenRouter:
  `deepseek/deepseek-v4.1-flash`.
- Variables `OPENROUTER_API_KEY`, `OPENROUTER_BASE_URL`, `OPENROUTER_APP_NAME` y
  `OPENROUTER_SITE_URL`.
- Sin audio, transcripción, imagen ni procesamiento asíncrono en esta etapa. La tabla
  admite esos tipos de uso para el futuro.

## Capabilities

### New Capabilities

- `ai`: configuración de proveedores/modelos y generación de texto.
- `activity-notes`: notas de texto por actividad.
- `activity-analysis`: análisis de una actividad con IA y su historial de resultados.

### Modified Capabilities

- `web-activities`: acciones funcionales de notas y análisis en el listado.

## Impact

- Nuevas tablas y migración de Alembic.
- Nuevo módulo `app/ai/` con proveedor, configuración y servicio.
- Nuevos módulos `app/notes/` y `app/analysis/` (o módulos equivalentes).
- Cambios en `/activities` y en el cliente tipado.
- Variables de entorno para OpenRouter; la clave no se guarda en la base.
- Tests de proveedor, notas, análisis, router y Playwright.
- Documentación en `docs/ai.md`, `docs/activity-notes.md` y actualizaciones de README
  y `docs/web.md`.
- Sin dependencias nuevas: se usa `httpx`.
