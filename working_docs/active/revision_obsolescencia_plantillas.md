# Revisión de obsolescencia y dependencias de plantillas — v0.6.0

Fecha: 2026-12-26. Objetivo: identificar plantillas/overrides **obsoletos** y mapear **dependencias**.
**No se elimina nada** sin autorización explícita (requisito del encargo).

## Inventario vivo (nada obsoleto detectado)

### Email Templates del catálogo (8) — todos VIGENTES
| Nombre | Consumidor | ¿Obsoleto? |
|---|---|---|
| ACC - Bienvenida de usuario | Alta de usuario (flujo de sistema) | No |
| ACC - Recuperación de contraseña | Restablecimiento de contraseña | No |
| GAS - Solicitud de aprobación… | `Notification` (Expense Claim, New → approver) | No |
| GAS - Comprobación… aprobada | `Notification` (Value Change · Approved) | No |
| GAS - Comprobación… rechazada | `Notification` (Value Change · Rejected) | No |
| GAS - Reembolso… realizado | `Notification` (Payment Entry, Submit) | No |
| SIS - Encabezado institucional | Parcial `header.html` (por nombre) | No — ahora consumido vía parcial |
| SIS - Firma personalizada | Parcial `signature.html` (por nombre) | No — ahora consumido vía parcial |

### Overrides Jinja y parciales — todos VIGENTES
| Archivo | Rol | ¿Obsoleto? |
|---|---|---|
| `templates/emails/email_footer.html` | Footer institucional (todos los correos) | No |
| `templates/emails/user_invitation.html` / `_cancelled` / `_expired` | Overrides de invitación | No |
| `templates/emails/new_notification.html` | **Nuevo** — homologa asignación/compartido/mención | No |
| `templates/includes/sis/environment_notice.html` | Aviso de entorno (conservado íntegro) | No |
| `templates/includes/sis/header.html` / `signature.html` | **Nuevos** — glue centralizado | No |
| `templates/includes/sis/origin_system.html` | **Nuevo** — identificación de origen | No |

**Conclusión:** no hay plantillas obsoletas en `buzola_translations`. El campo `response` de las 8 quedó
vacío (dedup), pero no es una plantilla: es contenido muerto que Frappe ya ignoraba con `use_html=1`.

## Grafo de dependencias (verificado: 9 includes resuelven, 0 faltantes)

```
email_footer.html ─┬─ frappe/.../email_footer.html        (footer nativo)
                   ├─ includes/sis/origin_system.html     (ERP + URL dinámicos)
                   └─ includes/sis/environment_notice.html

new_notification.html ─┬─ includes/sis/header.html ──► Email Template "SIS - Encabezado" (por nombre)
                       ├─ frappe/.../new_notification.html (cuerpo nativo)
                       └─ includes/sis/signature.html ──► Email Template "SIS - Firma" (por nombre)

user_invitation[_cancelled|_expired].html ─┬─ includes/sis/header.html
                                            ├─ frappe/.../user_invitation*.html
                                            └─ includes/sis/signature.html

ACC/* y GAS/* (response_html) ─┬─ includes/sis/header.html
                               └─ includes/sis/signature.html
```

- **Acoplamiento por nombre:** los parciales `header`/`signature` resuelven los componentes SIS por su
  `name` exacto (`SIS - Encabezado institucional`, `SIS - Firma personalizada`). Renombrarlos rompería el
  encabezado/firma (degradación silenciosa a vacío, sin error). Mantener los nombres estables.
- **Dependencia nativa:** los overrides incluyen las plantillas nativas por prefijo `frappe/...` — atadas a
  rutas de Frappe v16. Si Frappe renombra/retira una (p. ej. `new_notification.html`), el include fallaría;
  revisar en cada salto mayor de versión.

## Dependencia externa / pendiente de decisión

- **«Propuesta Ganada PMO»** (encargo 2c): Email Template **propiedad del catálogo privado de
  `erpnext_proposals`** (`catalog_data/catalog_loader.py`, CAT 2.4.0), referenciado por
  `Proposal Settings.won_notification_email_template` por Company. **No** pertenece a este repo. Migrarlo al
  diseño institucional es una decisión de **propiedad entre apps** → ver bloqueo en el reporte y ADR-0004.

## Recomendación

Ninguna eliminación. Toda la superficie está en uso. La única deuda es la dependencia de rutas nativas de
Frappe (riesgo de salto de versión), ya documentada arriba.
