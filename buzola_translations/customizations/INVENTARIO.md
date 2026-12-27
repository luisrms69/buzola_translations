# Inventario de componentes y plantillas aprobadas — Buzola Customizations

Rama: `feat/homologacion-plantillas-v0.7.0`. Actualizado 2026-12-26 (v0.7.0).

> **v0.7.0 (ver [ADR-0004](../../docs/adr/0004-simplificacion-y-homologacion-plantillas.md)):**
> deduplicación `response`/`response_html` (`response=""` con `use_html=1`, fuente única = `response_html`);
> centralización del encabezado/firma en parciales reutilizables; identificación dinámica del sistema de
> origen en el footer; homologación de asignaciones/compartidos/menciones vía override de `new_notification`.

## Clasificación y propiedad de plantillas (política de catálogo)

Regla para decidir **en qué app** vive cada plantilla de correo (sin Custom Fields, DocTypes ni mecanismos
adicionales de clasificación; la convención es el **nombre** de la plantilla):

| Categoría | Ejemplos | Propiedad (dónde se versiona) |
|---|---|---|
| **Institucionales comunes** | Encabezado, firma, footer, aviso de entorno, identificación de origen | **Buzola** (`buzola_translations`) |
| **Funcionales genéricas y transversales** | Accesos (ACC), notificaciones de escritorio, comprobación de gastos (GAS) | **Buzola** |
| **Funcionales específicas** | Correos propios del flujo de una app concreta | **La app correspondiente** |
| **Específicas de cliente** | «Propuesta Ganada PMO» (cliente del ecosistema) | **Catálogo privado del cliente** (p. ej. `erpnext_proposals`) |

- **Plantillas específicas de cliente — prefijo identificador obligatorio** en el `name`, p. ej.
  **`ACTI - Propuesta Ganada PMO`**. El prefijo evita colisiones por `name` entre catálogos y deja clara la
  propiedad. Reutilizan los **componentes institucionales de Buzola** (encabezado/firma/footer) por inclusión
  o por referencia, sin duplicarlos.
- **No se renombran** las plantillas existentes (deuda histórica aceptada): las actuales ACC/GAS/SIS
  permanecen en Buzola por continuidad aunque algunas sean "funcionales"; la política rige para plantillas
  **nuevas**.
- **«Propuesta Ganada PMO»** permanece bajo propiedad del **catálogo privado de `erpnext_proposals`**
  (cliente del ecosistema); su homologación institucional se hará **desde esa app**, reutilizando los componentes de
  Buzola. No se migra a este repo. Ver `working_docs/active/revision_obsolescencia_plantillas.md` y ADR-0004.

## Componentes SIS (Email Templates, aprobados)
| Nombre | Archivo catálogo | Rol |
|---|---|---|
| SIS - Encabezado institucional | `email_templates/sis/sis_encabezado_institucional.json` | Logo + compañía dinámicos (`Company.company_logo`) |
| SIS - Firma personalizada | `email_templates/sis/sis_firma_personalizada.json` | Firma institucional / personal |

## Parciales Jinja reutilizables (glue centralizado, v0.7.0)
| Parcial | Archivo | Contexto esperado | Rol |
|---|---|---|---|
| Encabezado | `templates/includes/sis/header.html` | `empresa`, `titulo` | Resuelve y renderiza el componente SIS - Encabezado **por nombre** (editable por sitio) |
| Firma | `templates/includes/sis/signature.html` | `empresa`, `area`, `personal`(opc.) | Resuelve y renderiza el componente SIS - Firma **por nombre** |
| Sistema de origen | `templates/includes/sis/origin_system.html` | — | Identificación dinámica del ERP (`Website/System Settings.app_name`) + URL del sitio |

Se incluyen con `{% include "templates/includes/sis/<parcial>.html" %}` desde Email Templates y overrides.
Verificado: `frappe.render_template` resuelve `{% include %}` dentro de `response_html` (ADR-0004 §2).

## Aviso de entorno de pruebas (SIS automático, aprobado)
| Elemento | Archivo | Mecanismo |
|---|---|---|
| Componente aviso | `templates/includes/sis/environment_notice.html` | Autodetección por URL (`get_url`). **Conservado íntegro.** |
| Override de pie | `templates/emails/email_footer.html` | Footer nativo + identificación de origen + aviso de entorno (sin recursión) |

## Homologación de notificaciones de escritorio (override nativo, v0.7.0)
| Override | Archivo | Cubre |
|---|---|---|
| Notificación del sistema | `templates/emails/new_notification.html` | **Asignaciones, documentos compartidos y menciones** (todas por `Notification Log → new_notification`) y demás entradas de Notification Log |

## ACC — accesos (Email Templates, aprobados)
| Nombre | Archivo catálogo | reference_doctype |
|---|---|---|
| ACC - Bienvenida de usuario | `email_templates/acc/acc_bienvenida_de_usuario.json` | — |
| ACC - Recuperación de contraseña | `email_templates/acc/acc_recuperacion_de_contrasena.json` | — |

## Invitaciones (overrides de plantilla nativa, aprobados)
| Override | Archivo |
|---|---|
| Invitación de usuario | `templates/emails/user_invitation.html` |
| Invitación cancelada | `templates/emails/user_invitation_cancelled.html` |
| Invitación expirada | `templates/emails/user_invitation_expired.html` |

## GAS — comprobación de gastos (Email Templates, aprobados)
| Nombre | Archivo catálogo | reference_doctype | Notification asociada (staging) |
|---|---|---|---|
| GAS - Solicitud de aprobación de comprobación de gastos | `email_templates/gas/gas_solicitud_de_aprobacion.json` | Expense Claim | Gastos - Solicitud (New) → `expense_approver` |
| GAS - Comprobación de gastos aprobada | `email_templates/gas/gas_comprobacion_aprobada.json` | Expense Claim | Gastos - Aprobación (Value Change · Approved) |
| GAS - Comprobación de gastos rechazada | `email_templates/gas/gas_comprobacion_rechazada.json` | Expense Claim | Gastos - Rechazo (Value Change · Rejected) |
| GAS - Reembolso de comprobación de gastos realizado | `email_templates/gas/gas_reembolso_realizado.json` | **Payment Entry** | Gastos - Reembolso pagado (Submit) |

## Cargador (actualización selectiva — ADR-0003)
`buzola_translations/customizations/loader.py` — explícito, por sitio, **con actualización selectiva** que
**preserva las modificaciones locales**. Un único mecanismo, dos modalidades:
- `loader.load` → **dry-run** (por defecto, sin escrituras): reporta qué haría.
- `loader.load --kwargs "{'apply': True}"` → aplica (crea/actualiza).

Clasificación por hash canónico del contenido: inexistente→instala · igual a estándar **actual**→omite ·
igual a estándar **anterior**→actualiza · **modificación local**→conserva y reporta (protegida) · ajena al
catálogo→no toca. Reporta: creadas · actualizadas · sin cambios · protegidas.

Versiones estándar conocidas en `customizations/standard_versions.json` (contenido en la app; empieza en
`0.5.0`). **Mantenimiento:** al cambiar el contenido de una plantilla en un nuevo release, **añadir** el
hash de la versión anterior al registro (no borrar previos) **antes** de publicar el nuevo JSON. **No**
convertir a fixtures.

## Comunicaciones que permanecen nativas (sin override)
Cambio de contraseña (Security Alert), 2FA/códigos de verificación, acceso por enlace de correo,
aviso de acceso del administrador, suplantación de cuenta. Reciben automáticamente el pie de
confidencialidad y el aviso de entorno de pruebas vía el override de footer.

## Avisos de respaldos (offsite_backups) — NO homologados por diseño
- **Origen:** app de terceros **`offsite_backups`** (extracción de las antiguas integraciones
  Dropbox/S3/Google Drive que Frappe retiró del core), no el core de Frappe v16. Emisor:
  `offsite_backups/.../offsite_backup_utils.py` → `send_email(success, service_name, doctype,
  email_field, error_status)`. Disparado por `scheduler_events` (daily/weekly/monthly).
- **Asuntos nativos:** `Backup Upload Successful` / `[Warning] Backup Upload Failed`.
- **Limitación de personalización:** el asunto y el cuerpo son **HTML inline** (string literal),
  enviados con `frappe.sendmail(message=...)`. **No** usan Email Template ni archivo Jinja resoluble
  por ruta → **no hay punto de override nativo** para asunto/cuerpo (a diferencia de las invitaciones).
- **Cobertura automática:** el **pie de confidencialidad nativo** y el **aviso de entorno de pruebas**
  (override `templates/emails/email_footer.html`) **sí se aplican** a estos correos, porque todo envío
  por `frappe.sendmail` pasa por `get_footer()`. Es lo que esta app puede garantizar de forma nativa.
- **Decisión:** conservar el comportamiento nativo de `offsite_backups`. **Descartados monkeypatches y
  modificaciones directas** a esa app.
- **Mejora futura posible:** contribuir un PR upstream a `offsite_backups` para que use Email Templates
  configurables. Fuera del alcance actual.
