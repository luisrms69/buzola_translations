# Documentación técnica

## Traducciones

- Mecanismo de sobrescritura de traducciones en Frappe v16 → [ADR-0000](../adr/0000-estado-inicial-app.md).
- Flujo de extracción (`generate-pot-file`), propuesta y compilación (`compile-po-to-mo`).
- Incorporación de apps y mantenimiento incremental → [ADR-0001](../adr/0001-incorporacion-apps-extractor-spa-mantenimiento-incremental.md).

## Personalizaciones institucionales

Decisión arquitectónica → [ADR-0002](../adr/0002-ampliacion-a-app-de-personalizaciones.md). Mecanismos:

- **Email Templates (metadata):** registros `Email Template` **nativos** versionados como JSON en
  `customizations/email_templates/**`. Se instalan/actualizan con el **cargador explícito**
  `customizations/loader.py` (`loader.load`), con **actualización selectiva** por hash canónico que
  **preserva las modificaciones locales** (ver [ADR-0003](../adr/0003-actualizacion-selectiva-del-loader.md)).
  No usa fixtures ni se ejecuta en `migrate`. Cinco escenarios por plantilla/sitio: inexistente→instala ·
  igual a estándar actual→omite · igual a estándar anterior→actualiza · con modificación local→conserva y
  reporta · ajena al catálogo→no toca. Versiones estándar anteriores en `customizations/standard_versions.json`
  (contenido en la app; sin dependencias externas ni red en ejecución). Modalidades: **`apply=False`
  (dry-run, por defecto, sin escrituras)** y **`apply=True` (aplicación)**. Desde **0.7.0** (ver
  [ADR-0004](../adr/0004-simplificacion-y-homologacion-plantillas.md)) las plantillas usan `use_html=1` con
  **fuente única `response_html`** (`response=""`, deduplicado) y centralizan el encabezado/firma en
  **parciales reutilizables** (`templates/includes/sis/header.html`, `signature.html`).
- **Overrides de plantilla nativa (Jinja):** resueltos por **convención de ruta** del jinja loader (las
  apps tienen precedencia sobre `frappe`), por lo que `buzola_translations`, al instalarse al final,
  sustituye sin tocar código nativo:
  - `templates/emails/user_invitation*.html` — invitaciones; usan los parciales SIS y degradan con gracia
    si los componentes no existen (bloque omitido → `{% include "frappe/..." %}` nativo igual, sin error).
  - `templates/emails/new_notification.html` — **homologa** las notificaciones de escritorio (asignaciones,
    documentos compartidos, menciones) que Frappe envía vía `Notification Log → new_notification`: resalta el
    contenido, conserva la descripción, atenúa las referencias internas, botón «Consultar documento» solo con
    enlace nativo; multilingüe y tolerante a notificaciones sin documento asociado.
  - `templates/emails/email_footer.html` — **conserva el pie nativo** (`{% include
    "frappe/templates/emails/email_footer.html" %}`), añade la identificación **dinámica del sistema de
    origen** y el aviso de entorno.
  - `templates/includes/sis/environment_notice.html` — aviso de entorno de pruebas, autodetectado por URL
    (`frappe.utils.get_url`); reutilizable desde cualquier plantilla. **Conservado íntegro.**
  - `templates/includes/sis/origin_system.html` — identificación dinámica del ERP de origen + URL del sitio.
- **Identidad dinámica:** `Website Settings.app_name`, `Global Defaults.default_company`,
  `Company.company_logo`, `Company.default_currency`. Sin datos de cliente en el repo.
- **Procedimiento de homologación** (dev · staging · producción), incluida la actualización de plantillas
  mediante el loader preservando vínculos y personalizaciones:
  [Homologación de plantillas](homologacion-plantillas.md).
- **`hooks.py` sin automatismos:** no declara `fixtures`, `after_install`, `after_migrate`, `doc_events`
  ni `boot`. Toda escritura es explícita vía `loader.load()`.

Inventario y estándar de redacción (fuente única, para no duplicar aquí):
`customizations/INVENTARIO.md` y `customizations/ESTANDAR_REDACCION.md`.

### Avisos de respaldo (`offsite_backups`) — no homologables

Los correos "Backup Upload Successful/Failed" los emite la app de terceros `offsite_backups`
(`offsite_backup_utils.py::send_email`) como **HTML inline** vía `frappe.sendmail(message=...)` — **no**
usan `Email Template` ni archivo Jinja resoluble por ruta, por lo que **no hay punto de override nativo**
para su asunto/cuerpo. Sí reciben automáticamente el **pie de confidencialidad** y el **aviso de entorno**
(todo `frappe.sendmail` pasa por `get_footer()` → override `email_footer.html`). Mejora futura posible: PR
upstream para que usen Email Templates. Detalle en `customizations/INVENTARIO.md`.

## Gobierno

Fuente única de decisiones de producto/alcance: documento rector en
`frappe-infrastructure/projects/buzola_translations/plan-rector.md`.
