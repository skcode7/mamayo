# Spec Delta

## MODIFIED Requirements

### Requirement: Configuración S3 local y producción

La API SHALL usar `S3_ENDPOINT`, `S3_PUBLIC_ENDPOINT`, `S3_BUCKET`, `S3_ACCESS_KEY`, `S3_SECRET_KEY` y `S3_REGION`. Los endpoints SHALL incluir esquema `http://` o `https://`; si falta el esquema, la API SHALL normalizarlo agregando `https://`. En local SHALL apuntar a MinIO; en producción a Backblaze. Si falta configuración, el endpoint es inválido o el almacenamiento no responde, la sincronización de actividades SHALL continuar y el FIT SHALL quedar deshabilitado con una advertencia que identifique el motivo.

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
