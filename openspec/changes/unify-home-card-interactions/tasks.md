# Tasks

## 1. Unificar las acciones de las tarjetas de Inicio

- [x] 1.1 Ajustar Última actividad y Seguimiento de sesiones para que su superficie principal active la acción actual, manteniendo **Ver todas** independiente y quitando la flecha decorativa; verificar activación con teclado, foco visible y que cada destino siga siendo correcto.
- [x] 1.2 Hacer que la superficie de Sugerencia de workout genere cuando no exista propuesta; conservar Reintentar, el enlace de configuración y los controles explícitos de propuestas existentes; verificar cada estado y su activación por teclado.
- [x] 1.3 Actualizar `docs/web.md` con la convención de activación directa y las acciones secundarias preservadas; verificar que la documentación coincide con las tarjetas implementadas.

## 2. Unificar el regreso a Inicio

- [x] 2.1 Cambiar `/training-schedule` a **Volver a inicio**, auditar las demás vistas internas y documentar la convención; verificar texto y destino `/` en cada enlace de regreso.

## 3. Integración visual y técnica

- [x] 3.1 Ejecutar `pnpm check && pnpm build` desde `apps/web` y revisar las tarjetas a 360 px y escritorio; verificar que no haya desbordamiento horizontal y que mouse/touch y teclado activen las acciones previstas sin interferir con enlaces secundarios o decisiones de sugerencias.
