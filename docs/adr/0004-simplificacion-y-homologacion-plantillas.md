# ADR-0004 — Simplificación de plantillas y homologación de notificaciones institucionales

- **Estado:** **Aceptado** — arquitectura actual conservada (ver análisis previo); implementado en la rama
  `feat/homologacion-plantillas-v0.7.0` (release objetivo **0.7.0**; v0.6.0 ya estaba liberada —tag `v0.6.0`—
  con solo el cambio de loader de [ADR-0003], sin cambios de contenido de plantillas).
- **Fecha:** 2026-12-26
- **Relación:** complementa [ADR-0002](0002-ampliacion-a-app-de-personalizaciones.md) (personalizaciones y
  carga explícita) y [ADR-0003](0003-actualizacion-selectiva-del-loader.md) (actualización selectiva por
  hash). **No** cambia la arquitectura: los `Email Template` siguen siendo nativos, editables por sitio, y
  el loader conserva íntegras sus capacidades (dry-run, hash, protección de modificaciones locales).

## Contexto

Tras evaluar si convenía migrar las plantillas a un esquema puramente Jinja, se decidió **conservar la
arquitectura actual** (Email Template + loader selectivo): es la que preserva la personalización por sitio
desde la interfaz, la distribución granular de mejoras y la protección por hash. El esfuerzo se concentra en
**perfeccionar** ese esquema, no en cambiarlo. Se detectaron tres focos de trabajo repetitivo y dos mejoras
institucionales autorizadas.

## Decisión

### 1. Deduplicación `response` / `response_html` (compatibilidad verificada)
`EmailTemplate.response_` (frappe) devuelve `response_html` cuando `use_html` está activo e **ignora**
`response` (que además no es `reqd` y tiene `depends_on: eval:!doc.use_html`). Todas las plantillas del
catálogo usan `use_html=1`, por lo que `response` era contenido muerto y duplicado (fuente de divergencias
de formato). **Decisión:** `response = ""` en las 8 plantillas; **fuente única = `response_html`**.
No se modifica la función de hash (sigue sobre los 5 campos), de modo que los hashes **0.5.0** del registro
siguen válidos: un sitio con 0.5.0 entra a *update*, uno con ediciones locales a *protegida*.

### 2. Centralización del encabezado y la firma (glue reutilizable)
La invocación del encabezado y la firma SIS se repetía, idéntica, al inicio y al final de cada plantilla y
override. Se extrae a **dos parciales Jinja reutilizables**:
`templates/includes/sis/header.html` y `templates/includes/sis/signature.html`. Cada plantilla define el
contexto (`empresa`, `titulo`, `area`, `personal`) y hace `{% include %}`.

**Verificado empíricamente:** `frappe.render_template` sobre `response_html` usa `jenv.from_string` con el
loader de apps (`get_jloader`), por lo que `{% include "templates/includes/..." %}` **resuelve** dentro de un
Email Template. Los parciales siguen resolviendo los componentes **SIS por nombre** (`frappe.db.get_value` →
`render_template`), así que la plantilla SIS sigue siendo **editable por sitio** y su edición fluye a todas
las comunicaciones. No se relocaliza ni se elimina ningún componente SIS: se centraliza solo el *glue*.

### 3. Mejoras institucionales (overrides nativos, sin tocar apps de terceros)
- **Identificación dinámica del sistema de origen en el footer** — nuevo parcial
  `templates/includes/sis/origin_system.html` (nombre del ERP por `Website Settings.app_name` → respaldo
  `System Settings.app_name` → genérico; URL por `frappe.utils.get_url`). Se añade al override
  `templates/emails/email_footer.html`, que aplica a **todos** los correos. Identidad 100 % dinámica.
- **Homologación de asignaciones, documentos compartidos y menciones** — todas se envían por
  `Notification Log → frappe.sendmail(template="new_notification")`. Un **único** override
  `templates/emails/new_notification.html` (encabezado + cuerpo nativo incluido por prefijo + firma) las
  homologa de una vez (y cualquier otra entrada de Notification Log).
- **Aviso de entorno de pruebas** — se conserva **íntegro** (`templates/includes/sis/environment_notice.html`).

### 4. Invariantes conservadas
`use_html=1`; loader explícito por sitio, dry-run por defecto, actualización selectiva por hash y protección
de modificaciones locales **sin cambios**; **no** fixtures, **no** escrituras en `migrate`/`after_install`,
**no** DocTypes; identidad institucional dinámica; **no** se altera el comportamiento del Custom Field
`enabled` de CRM (ver más abajo).

### 5. Campo `enabled` (CRM) — comportamiento no modificado
`enabled` es un Custom Field que **solo** instala Frappe CRM (default `0`) y que **solo** consume el
compositor de correos del frontend de CRM. Ni el core de Frappe (Notification, invitaciones, Notification
Log), ni ERPNext, ni HRMS lo usan. El catálogo **no** lo declara y el loader **no** lo toca ni lo incluye en
el hash → portable en sitios **sin** CRM y respeta el estado por sitio en los que **sí** lo tienen.

## Consecuencias

- **Positivas:** menos duplicación (una sola fuente de cuerpo; glue en un único lugar); homologación
  institucional de tres familias de notificaciones nativas con un único punto de override; footer con
  identificación de origen dinámica; cero cambios en apps de terceros; arquitectura, loader y protección por
  hash intactos; render validado (ver `one_offs/render_examples.py` y el ZIP de ejemplos).
- **Limitaciones aceptadas:**
  - El override de `new_notification.html` aplica a **todas** las entradas de Notification Log del sitio
    (no solo asignación/compartido/mención); es el comportamiento institucional deseado (overlay uniforme).
  - Los parciales dependen de que los componentes SIS existan en el sitio; si faltan, el encabezado/firma se
    degradan a vacío sin romper el correo (igual que antes).

## Pendiente de autorización (fuera de este ADR hasta decidirse)
- **«Propuesta Ganada PMO»:** ese Email Template lo **crea y versiona el catálogo privado de
  `erpnext_proposals`** (no esta app) y lo referencia `Proposal Settings.won_notification_email_template` por
  Company. Homologarlo desde `buzola_translations` implica una decisión de **propiedad entre apps** (quién es
  el dueño del Email Template y cómo se evita doble owner por `name`). **Bloqueado** hasta autorización.

## Alternativa descartada
**Migrar las plantillas a Jinja puro** — descartada: regresaría en personalización por sitio, preservación de
ediciones locales y multisitio. La reutilización ya existía; el trabajo repetitivo real (glue + doble cuerpo)
se resuelve dentro del esquema actual.
