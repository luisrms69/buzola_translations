# ADR-0002 — Ampliación de `buzola_translations` a app transversal de personalizaciones

- **Estado:** **Aceptado** — decisión aprobada por el usuario; implementada en la v0.5.0
  (primer paquete de personalizaciones de correo).
- **Fecha:** 2026-12-25
- **Contexto de versión:** Frappe 16.x / ERPNext 16.x / HRMS 16.x en bench v16.
- **Relación:** complementa [ADR-0000](0000-estado-inicial-app.md) (mecanismo de traducciones) y
  [ADR-0001](0001-incorporacion-apps-extractor-spa-mantenimiento-incremental.md) (incorporación de apps al
  catálogo). No los supersede: el catálogo `.po` sigue vigente sin cambios.

## Contexto

`buzola_translations` nació como catálogo de traducciones español (México) que se superpone a las apps
del ecosistema (ADR-0000). Surge la necesidad de distribuir, de forma institucional y portable,
**personalizaciones nativas** de Frappe/ERPNext (plantillas de correo con identidad corporativa,
overrides de comunicaciones nativas). La disyuntiva: **crear una app nueva** para personalizaciones vs.
**ampliar el propósito** del app existente.

El gobierno del proyecto (propósito, alcance, exclusiones) vive en el documento rector
`frappe-infrastructure/projects/buzola_translations/plan-rector.md`. Este ADR registra localmente las
decisiones arquitectónicas ya aprobadas.

## Decisión

1. **Reutilizar `buzola_translations` como aplicación transversal de personalizaciones institucionales**
   (nombre visible **"Buzola Customizations"**), en lugar de crear una app nueva. Se evita multiplicar
   apps, órdenes de instalación y gobernanza para un propósito afín (overlay institucional no intrusivo).
2. **Conservar el nombre técnico** `buzola_translations` y **las traducciones existentes** intactas
   (catálogo `.po`, orden de instalación, ADR-0000/0001). El cambio es de `app_title`, no de `app_name`.
3. **Separar traducciones de personalizaciones** en el árbol del módulo: el catálogo en `locale/`; las
   personalizaciones en `customizations/` (metadata) y `templates/` (overrides Jinja). Dominios
   independientes, sin acoplar sus pipelines.
4. **Usar DocTypes y mecanismos nativos de Frappe**: las plantillas son `Email Template` nativos; los
   overrides de correo usan la resolución por convención de ruta del jinja loader
   (`templates/emails/*`, `templates/includes/*`). **No** se crean DocTypes propios, ni se forkean apps,
   ni se modifica código nativo.
5. **Distribuir las configuraciones mediante carga explícita** (`customizations/loader.py`,
   insert-if-absent), invocada por sitio bajo demanda. La instalación de plantillas es **explícita**, no
   automática.
6. **No usar fixtures ni escrituras automáticas en `migrate`/`after_install`**: `hooks.py` no declara
   `fixtures`, `after_install`, `after_migrate`, `doc_events` ni `boot`. La metadata no se versiona como
   fixture porque `Email Template` es editable por cliente y no debe sobrescribirse en cada `migrate`.
7. **Preservar las personalizaciones de cada cliente**: el loader es insert-if-absent — nunca
   sobrescribe ni modifica un `Email Template` existente; cada cliente puede editar sus plantillas desde
   el DocType nativo sin que una actualización del app las revierta.

## Consecuencias

- **Positivas:** una sola app/instalación/gobernanza; metadata nativa y portable (`bench install-app` /
  carga explícita); sin intrusión en apps de terceros; respeta las ediciones del cliente; el catálogo de
  traducciones no se ve afectado.
- **Limitaciones aceptadas:**
  - La instalación de plantillas **no** es automática: requiere ejecutar el loader por sitio (ver
    [documentación técnica](../tecnico/index.md) y [manual de usuario](../usuario/index.md)).
  - La vinculación de plantillas a `System Settings` (ACC) y a `Notification.email_template` (GAS) es
    **manual y por sitio** — el app no la asigna automáticamente.
  - Los avisos de respaldo de la app de terceros `offsite_backups` **no** son homologables en
    asunto/cuerpo (HTML inline, sin punto de override nativo); solo reciben el pie de confidencialidad y
    el aviso de entorno vía el override de footer. Detalle en
    `buzola_translations/customizations/INVENTARIO.md`.
- **Requiere** que `buzola_translations` siga siendo la **última** en `installed_apps` (invariante de
  ADR-0000 para el overlay de traducciones; no afecta a las personalizaciones).

## Alcance y estándar

- **Inventario aprobado** de componentes y plantillas: `buzola_translations/customizations/INVENTARIO.md`.
- **Estándar institucional y de redacción** de los correos:
  `buzola_translations/customizations/ESTANDAR_REDACCION.md`.
- **Identidad institucional dinámica** (sin datos de cliente en el repo): nombre del ERP
  (`Website Settings.app_name`), compañía/logo (`Company`), pie de confidencialidad (nativo) y aviso de
  entorno de pruebas (componente SIS autodetectado por URL).

## Alternativa descartada

**Crear una app nueva** (`buzola_customizations`) separada del catálogo de traducciones. Se descartó por:
duplicar instalación/orden/gobernanza para un overlay institucional de la misma naturaleza no intrusiva;
fragmentar el punto único de "capa Buzola" sobre el ecosistema; y no aportar aislamiento real (ambos
dominios ya viven separados por subárbol dentro del mismo módulo).
