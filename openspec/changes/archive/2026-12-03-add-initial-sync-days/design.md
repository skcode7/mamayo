# Design

## Context

Ver `proposal.md - Why`.

Hoy `ManualSyncService.run()` no recibe parámetros: usa 7 días para actividades y salud,
y `today + 14` para planes. El onboarding solo guarda el perfil y navega; no ejecuta
ninguna sincronización. El cliente expone `syncAll()` sin días y el menú del dashboard
lo llama sin argumentos. Los tests de `manual_sync` usan fakes con firmas fijas.

## Goals / Non-Goals

**Goals:**

- Permitir una primera carga de 20 días elegida en onboarding.
- Dejar la sincronización manual normal en 5 días de lookback.
- Mantener planes/calendario con el rango actual de hoy a +14 días.
- Mostrar progreso y permitir reintentar si la primera sync falla.
- Aislar los defaults para moverlos luego a una tabla de configuración.

**Non-Goals:**

- Crear tabla de parámetros o persistir los días en esta iteración.
- Cambiar la lógica interna de actividades, salud o planes.
- Sincronizar en background con worker, cola o cron.
- Ajustar el rango de planes por día de lookback.
- Cambiar el flujo de auth o el contrato de perfil.

## Decisions

### 1. Reutilizar `/sync/manual` con `days`

`POST /sync/manual` recibe `days` como query param validado entre 1 y 90, con default
5. `ManualSyncService.run(days)` usa ese valor para actividades y salud; planes sigue
con `today` a `today + 14`.

Alternativas:

- Endpoint separado `/sync/initial`: duplica la orquestación y los resultados por
  ámbito. Se descarta.
- Pasar los días en el body: el endpoint no tiene body y un query param es coherente
  con los endpoints de sync existentes.

La constante `DEFAULT_MANUAL_SYNC_DAYS = 5` y el límite 90 quedan en el módulo de sync
manual para poder moverlos a configuración después.

### 2. La PWA orquesta la primera sincronización

El onboarding guarda el perfil con `POST /profile/onboarding` y, al recibir éxito,
llama a `syncAll(initialSyncDays)` con default 20. Así el guardado no queda bloqueado
por una sincronización larga y la UI puede mostrar el avance.

Alternativa: ejecutar la sync dentro del endpoint de onboarding. Se descarta porque
una carga de 20 días puede tardar varios minutos y un fallo de COROS no debe impedir
que el perfil quede guardado.

### 3. Estado posterior al guardado

El onboarding pasa por tres fases visibles: formulario, guardando y sincronizando. Si
la sincronización falla después de guardar el perfil:

- Muestra “Perfil guardado, sincronización incompleta”.
- Ofrece **Reintentar sincronización** y **Continuar al dashboard**.
- No vuelve a enviar el onboarding, porque el perfil ya está completo.

Si el usuario recarga en ese punto, el layout lo manda al dashboard y puede reintentar
la sync normal de 5 días desde el menú.

### 4. Días iniciales solo en la solicitud

El número elegido se usa para la llamada de sincronización y no se guarda en la base.
La tabla de configuración futura decidirá si se persiste. Esto evita una migración y
mantiene el cambio acotado.

### 5. Planes conservan su ventana

El lookback aplica solo a actividades y salud. Planes mantiene `today` a `today + 14`
porque alimenta el próximo workout y el calendario, no un historial hacia atrás.

## Risks / Trade-offs

- **Sincronización de 20 días con FIT puede tardar** → mostrar progreso, no bloquear
  el guardado y permitir reintentar; el usuario puede continuar al dashboard.
- **Doble clic o recarga durante la sync** → deshabilitar el formulario y usar fases;
  si recarga, el perfil ya está completo y no se repite el onboarding.
- **Fallo parcial de ámbitos** → el resultado por ámbito ya existe; la UI debe mostrar
  el resumen y no presentar la sync como completa.
- **Defaults dispersos** → centralizarlos en constantes y documentarlos; la tabla de
  configuración queda para un cambio posterior.
- **Planes no usan `days`** → documentarlo para evitar expectativas incorrectas.

## Migration Plan

1. Agregar `days` al router y servicio de sync manual, con default 5.
2. Actualizar tests de servicio y router para verificar 5 y un valor inicial de 20.
3. Regenerar el schema web y actualizar `syncAll(days)`.
4. Implementar el campo y las fases del onboarding; conectar la sync inicial.
5. Documentar defaults y flujo; verificar build y PWA.
6. Rollback: volver a los 7 días fijos y quitar la sync del onboarding; no hay datos
   ni migraciones que revertir.

## Open Questions

Ninguna.
