# Spec Delta

## ADDED Requirements

### Requirement: Acceso al seguimiento planificado y realizado

Inicio SHALL ofrecer un enlace visible a `/training-schedule` para consultar la comparación de sesiones dentro de Mamayo. El acceso SHALL conservar los atajos existentes a COROS.

#### Scenario: Abrir seguimiento interno

- **WHEN** el usuario activa el enlace de seguimiento desde Inicio
- **THEN** la PWA navega a `/training-schedule`
- **AND** mantiene disponible el atajo para abrir el calendario de COROS
