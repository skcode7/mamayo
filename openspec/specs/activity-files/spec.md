# activity-files Specification

## Purpose
Conservar los archivos FIT originales de COROS en almacenamiento S3-compatible para auditoría, reprocesamiento y análisis posteriores, sin depender del servicio externo.

## Requirements

### Requirement: Descarga y almacenamiento del FIT

Durante la sincronización, la API SHALL obtener la URL de descarga del FIT de cada actividad, SHALL descargar el archivo y SHALL guardarlo en S3 con una clave estable por actividad. La base SHALL conservar solo metadatos y la referencia al objeto.

#### Scenario: Actividad con FIT disponible

- **WHEN** una actividad sincronizada tiene archivo FIT
- **THEN** la API lo descarga y lo guarda en S3
- **AND** registra clave, tamaño, checksum y fecha de descarga

#### Scenario: FIT no disponible

- **WHEN** COROS no entrega URL para una actividad
- **THEN** la actividad se conserva sin archivo
- **AND** la sincronización de actividades no falla

### Requirement: Idempotencia del archivo

La API SHALL omitir la descarga si la actividad ya tiene un archivo registrado y el objeto existe en S3. Si el registro existe pero el objeto falta, SHALL volver a descargarlo.

#### Scenario: Sincronización repetida

- **WHEN** se sincroniza una actividad que ya tiene FIT en S3
- **THEN** no se descarga de nuevo
- **AND** el contador de archivos omitidos aumenta

#### Scenario: Objeto perdido

- **WHEN** existe el registro pero el objeto no está en S3
- **THEN** la API vuelve a descargar y reemplaza el archivo

### Requirement: Cuota y errores de descarga

La API SHALL respetar la cuota diaria de archivos FIT de COROS y SHALL registrar los errores de descarga sin abortar la importación de actividades. Si se alcanza la cuota, la sincronización SHALL finalizar con una advertencia y las actividades quedan sin archivo.

#### Scenario: Cuota alcanzada

- **WHEN** COROS rechaza una descarga por cuota
- **THEN** la ejecución registra una advertencia
- **AND** las actividades y sus metadatos permanecen guardados

#### Scenario: Error de red

- **WHEN** falla la descarga o la subida a S3
- **THEN** el archivo no se registra como completo
- **AND** el error queda en el resumen de la sincronización

### Requirement: Integridad y metadatos del archivo

La API SHALL calcular el checksum SHA-256 y el tamaño del archivo antes de registrar la subida. El tipo de contenido SHALL ser `application/octet-stream` o el MIME de FIT disponible.

#### Scenario: Archivo íntegro

- **WHEN** la descarga y la subida terminan
- **THEN** el registro contiene tamaño, SHA-256 y clave S3
- **AND** el checksum corresponde al archivo almacenado

### Requirement: Acceso controlado al FIT

La API SHALL exponer una URL firmada de corta duración para descargar el FIT de una actividad. Si la actividad no tiene archivo, SHALL responder `404`. La URL firmada no SHALL persistirse ni registrarse en logs.

#### Scenario: Descarga autorizada

- **WHEN** se solicita el FIT de una actividad con archivo
- **THEN** la API devuelve una URL firmada temporal
- **AND** no devuelve el binario desde PostgreSQL

#### Scenario: Actividad sin archivo

- **WHEN** se solicita el FIT de una actividad sin archivo
- **THEN** la API responde `404`

### Requirement: Configuración S3 local y producción

La API SHALL usar `S3_ENDPOINT`, `S3_PUBLIC_ENDPOINT`, `S3_BUCKET`, `S3_ACCESS_KEY`, `S3_SECRET_KEY` y `S3_REGION`. Los endpoints SHALL incluir esquema; si falta, la API SHALL agregar `https://`. En local SHALL apuntar a MinIO; en producción a Backblaze. Si falta configuración, el endpoint es inválido o el almacenamiento no responde, la sincronización SHALL continuar y el FIT SHALL quedar deshabilitado con una advertencia del motivo.

#### Scenario: MinIO local

- **WHEN** la API corre con el endpoint local de MinIO
- **THEN** los FIT se guardan en el bucket configurado

#### Scenario: S3 sin configurar

- **WHEN** faltan variables de S3
- **THEN** la API no falla al sincronizar actividades
- **AND** el resumen indica que el FIT no se descargó

#### Scenario: Endpoint sin esquema

- **WHEN** `S3_ENDPOINT` llega sin `http://` o `https://`
- **THEN** la API lo normaliza con `https://`
- **AND** la sincronización intenta usar el almacenamiento sin fallar al construir el cliente

#### Scenario: Configuración S3 inválida

- **WHEN** el endpoint no se puede interpretar o el cliente S3 no se puede crear
- **THEN** la API deshabilita solo el almacenamiento de FIT
- **AND** las actividades, la salud y los planes se sincronizan
- **AND** el resumen incluye una advertencia accionable sobre S3

#### Scenario: Almacenamiento no disponible

- **WHEN** el bucket no existe o no responde
- **THEN** la sincronización de actividades termina correctamente
- **AND** el FIT se omite con una advertencia
- **AND** no se revierte la importación de actividades

#### Scenario: URL firmada sin S3

- **WHEN** se solicita el FIT de una actividad y S3 no está disponible
- **THEN** la API responde `503` con un mensaje seguro
- **AND** no expone credenciales, endpoints internos ni detalles del cliente
