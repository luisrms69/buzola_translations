# Inventario de componentes y plantillas aprobadas — Buzola Customizations

Rama: `feat/customizations-email-templates`. Actualizado 2026-12-25.

## Componentes SIS (Email Templates, aprobados)
| Nombre | Archivo catálogo | Rol |
|---|---|---|
| SIS - Encabezado institucional | `email_templates/sis/sis_encabezado_institucional.json` | Logo + compañía dinámicos (`Company.company_logo`) |
| SIS - Firma personalizada | `email_templates/sis/sis_firma_personalizada.json` | Firma institucional / personal |

## Aviso de entorno de pruebas (SIS automático, aprobado)
| Elemento | Archivo | Mecanismo |
|---|---|---|
| Componente aviso | `templates/includes/sis/environment_notice.html` | Autodetección por URL (`get_url`) |
| Override de pie | `templates/emails/email_footer.html` | Extiende el footer nativo (incluye nativo sin recursión) |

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
