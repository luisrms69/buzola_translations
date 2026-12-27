# Homologación de plantillas de correo — procedimiento (dev · staging · producción)

Procedimiento para publicar y aplicar la capa institucional de correo (Email Templates del catálogo +
overrides Jinja) en cualquier sitio, preservando las personalizaciones locales. Ver
[ADR-0004](../adr/0004-simplificacion-y-homologacion-plantillas.md) y
[ADR-0003](../adr/0003-actualizacion-selectiva-del-loader.md).

## Dos mecanismos, dos disparadores

| Componente | Archivos | Cómo se aplica en un sitio |
|---|---|---|
| **Email Templates** (ACC/GAS/SIS) | `customizations/email_templates/**.json` | **Loader explícito** `loader.load` (dry-run → `apply=True`). Escribe en BD. |
| **Overrides Jinja** (footer, invitaciones, `new_notification`) y **parciales** (`includes/sis/*`) | `templates/emails/*.html`, `templates/includes/sis/*.html` | **Automático** al desplegar el código de la app (`bench update` / `get-app` + `clear-cache`). **No** usa loader ni BD. |

> Consecuencia: actualizar los overlays Jinja **no** requiere el loader; actualizar los Email Templates **sí**.
> El loader **nunca** toca overrides ni plantillas con modificaciones locales.

## Fase DEV (este bench)

1. Editar el catálogo / overrides en la rama de trabajo.
2. Recalcular hashes canónicos y **registrar la versión anterior** en `standard_versions.json` (no borrar
   previos) — ver `one_offs/compute_hashes_060.py`.
3. Validar render (solo lectura, sin BD ni correos): `bench --site <dev> console < one_offs/render_examples.py`
   → revisar `one_offs/render_output/*.html` (o el ZIP de ejemplos).
4. **Email Templates:** dry-run y luego aplicar en el sitio dev:
   ```bash
   bench --site <dev> execute buzola_translations.customizations.loader.load                       # dry-run
   bench --site <dev> execute buzola_translations.customizations.loader.load --kwargs "{'apply': True}"
   ```
5. **Overrides Jinja:** `bench --site <dev> clear-cache` (el código ya está en la app) y QA visual.
6. QA visual del correo real en el sitio dev (sin enviar a terceros).

## Fase STAGING

> Requiere autorización para operar en staging. **No** enviar correos reales a destinatarios externos.

1. Desplegar la rama aprobada / release en el bench de staging por el flujo soportado
   (`bench get-app`/`update` + `build` + `migrate`), con `buzola_translations` **última** en `installed_apps`.
2. `bench --site <staging> clear-cache` → los overrides Jinja (footer/invitaciones/`new_notification`) quedan
   activos automáticamente.
3. **Email Templates — dry-run primero** y revisar el reporte, en especial **protegidas** (modificaciones
   locales que NO se tocarán):
   ```bash
   bench --site <staging> execute buzola_translations.customizations.loader.load
   ```
4. Si el reporte es el esperado, **aplicar**:
   ```bash
   bench --site <staging> execute buzola_translations.customizations.loader.load --kwargs "{'apply': True}"
   ```
5. QA visual (idealmente contra una cuenta de correo de prueba). Verificar: encabezado/firma dinámicos,
   identificación de origen y aviso de entorno en staging; asignación/compartido/mención homologadas.

## Fase PRODUCCIÓN

> **Cambios manuales en producción prohibidos salvo autorización explícita.** El despliegue de código va por
> el flujo de infraestructura (Ansible/MSP). Aquí solo se describe la aplicación del catálogo por sitio.

1. **Respaldo** del sitio antes de cualquier aplicación: `bench --site <prod> backup`.
2. Código desplegado por el flujo soportado; `buzola_translations` **última** en `installed_apps`;
   `clear-cache`.
3. **Dry-run obligatorio** y revisión del reporte (confirmar que las **protegidas** son las esperadas):
   ```bash
   bench --site <prod> execute buzola_translations.customizations.loader.load
   ```
4. Solo con autorización explícita para ESE sitio, **aplicar**:
   ```bash
   bench --site <prod> execute buzola_translations.customizations.loader.load --kwargs "{'apply': True}"
   ```
5. `clear-cache` y verificación. El aviso de entorno de pruebas **no** aparece en producción (autodetección
   por URL).

## Reversibilidad

- **Overrides Jinja:** se revierten desplegando la versión anterior del código + `clear-cache`. No hay estado
  en BD.
- **Email Templates:** el loader nunca borra. Para revertir una plantilla a una versión anterior se publica el
  JSON anterior (su hash ya está en `standard_versions.json`) y se re-aplica el loader. Las modificaciones
  locales del cliente nunca se sobrescriben.

## Notas

- El Custom Field `enabled` (CRM) **no** se gestiona aquí: es estado por sitio y no afecta a estas
  comunicaciones (ver ADR-0004 §5).
- Normalizaciones server-side de Frappe sobre HTML podrían hacer que una recién instalada no reproduzca byte a
  byte el JSON; el hash normaliza formato. Verificar con el dry-run antes de aplicar.
