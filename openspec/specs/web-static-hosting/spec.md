# web-static-hosting Specification

## Purpose

Define cómo se construye y sirve la PWA de Mamayo en producción para que sus rutas cliente, recursos estáticos y configuración pública de API funcionen desde el dominio HTTPS.

## Requirements

### Requirement: Production PWA bundle is served

El hosting de producción SHALL servir el bundle estático generado por la aplicación web y SHALL incluir en la configuración pública de cliente la URL de API definida para ese build.

#### Scenario: Build uses production API URL

- **WHEN** se construye la imagen con `PUBLIC_API_URL` configurada para producción
- **THEN** el cliente web usa esa URL para sus solicitudes
- **AND** la configuración pública no contiene claves ni credenciales

### Requirement: Client-side routes resolve directly

El hosting de producción SHALL devolver el shell de la PWA para rutas cliente que no correspondan a un archivo estático existente.

#### Scenario: Abrir o recargar una ruta interna

- **WHEN** el navegador solicita directamente `/login` o `/activities`
- **THEN** el servidor devuelve el shell de la PWA
- **AND** SvelteKit muestra la ruta solicitada

#### Scenario: Recurso estático inexistente

- **WHEN** el navegador solicita un recurso estático que no existe
- **THEN** el servidor responde `404`
- **AND** no devuelve `index.html` como si fuera ese recurso

### Requirement: PWA update resources can be revalidated

El hosting de producción SHALL permitir que el navegador revalide el service worker, el manifest y la configuración pública para detectar nuevos builds.

#### Scenario: Publicar una versión nueva

- **WHEN** se despliega una versión nueva de la PWA
- **THEN** las solicitudes a `sw.js`, `manifest.webmanifest` y `/_app/env.js` permiten revalidación sin conservar indefinidamente la versión anterior
