# CONTINUITY.md — buzola_translations (Buzola Customizations)

**Fecha:** 2026-12-26
**Rama activa:** `feat/homologacion-plantillas-v0.7.0` (`version-16` es la protegida)
**Tarea actual:** **0.7.0** — simplificación de plantillas (dedup + centralización) y homologación de
notificaciones institucionales. Arquitectura actual **conservada** (decisión aprobada). Implementación y
render validados; **sin commit/push** (esperando autorización; `/ship` no invocado).

> **Corrección de versión:** el instructivo decía "v0.6.0", pero `v0.6.0` **ya está tageada** (release del
> loader, ADR-0003). Este trabajo es el primer cambio de contenido de plantillas desde entonces → **0.7.0**.
> Pendiente de confirmación del usuario.

---

## Recuperación rápida

Se conservó la arquitectura Email Template + loader (no se migró a Jinja). Trabajo realizado en 0.7.0:
1. **Dedup** `response`/`response_html`: `response=""` en las 8 (compat verificada: `use_html=1` ⇒ Frappe usa
   `response_html` e ignora `response`). Fuente única = `response_html`. Hash sin cambios → 0.5.0/0.6.0 → *update*.
2. **Centralización** del encabezado/firma en parciales `templates/includes/sis/header.html` y `signature.html`
   (verificado: `{% include %}` resuelve dentro de `response_html`). SIS siguen siendo Email Templates editables.
3. **Footer**: identificación dinámica del sistema de origen (`templates/includes/sis/origin_system.html`).
4. **Homologación** asignación/compartido/mención: override único `templates/emails/new_notification.html`.
5. Aviso de entorno **conservado íntegro**. `enabled` (CRM) **no** modificado.
Ver [[adr-0004]] (`docs/adr/0004`) y `docs/tecnico/homologacion-plantillas.md`.

Objetivo inmediato:
Confirmar versión 0.7.0 + decisión sobre «Propuesta Ganada PMO» (bloqueado, ver abajo); luego `/ship`.

---

## Estado actual

### Ya cerrado
- v0.7.0 **confirmada** por el usuario; rama `feat/homologacion-plantillas-v0.7.0`.
- 8 JSON del catálogo reescritos (parciales + `response=""`); 3 invitaciones y footer refactorizados;
  parciales `header`/`signature`/`origin_system` creados.
- Override `new_notification.html` **rediseñado** a los requisitos autorizados (punto 4): resalta el
  contenido, conserva la descripción, atenúa referencias internas, botón «Consultar documento» solo si hay
  enlace nativo, multilingüe (`_()`) y tolerante a notificaciones **sin** documento. Validado en render.
- `standard_versions.json`: entradas **0.7.0** (hashes verificados == runtime); 0.5.0 conservado.
- **Clasificación y propiedad de plantillas** documentada en INVENTARIO (institucionales/funcionales/cliente
  + prefijo de cliente p. ej. `ACTI - …`; sin renombres, sin Custom Fields/DocTypes).
- Render de validación (solo lectura, sin BD ni correos): `one_offs/render_examples.py` → 10 HTML limpios
  (0 Jinja sin renderizar), incl. casos con y sin documento. ZIP:
  `~/Descargas/buzola_customizations_render_v0.7.0.zip` (v0.6.0 retirado).
- Docs: ADR-0004 (+ index), procedimiento de homologación dev/staging/prod, INVENTARIO, revisión de
  obsolescencia (`working_docs/active/revision_obsolescencia_plantillas.md`). Bump 0.6.0 → 0.7.0.

### Pendiente inmediato
1. **Revisión visual del usuario** del ZIP v0.7.0 y **autorización para `/ship`** (no ejecutado aún).

### Pendiente en OTRA app (ERPNext Proposals — no en este repo)
- **Homologar «Propuesta Ganada PMO»** al diseño institucional **desde la sesión de `erpnext_proposals`**
  (cliente del ecosistema; catálogo privado), reutilizando los componentes institucionales de Buzola (encabezado/firma/footer). El Email
  Template permanece bajo propiedad del **catálogo privado** de esa app (CAT 2.4.0), referenciado por
  `Proposal Settings.won_notification_email_template`. Para nuevas plantillas de cliente, prefijo `ACTI - …`.
  Fuera del alcance de este PR; no se toca `erpnext_proposals` aquí.

### No repetir
- Investigación de arquitectura/compatibilidad ya hecha (ADR-0004). No reabrir el debate Jinja-vs-Email-Template.
- No enviar correos reales; no tocar staging/producción ni otras apps; no `/ship` sin autorización.

---

## Riesgos / cuidados
- Override `new_notification.html` aplica a **todas** las entradas de Notification Log (institucional, deseado).
- Overrides incluyen plantillas nativas por ruta `frappe/...` → revisar en saltos mayores de versión de Frappe.
- Normalización server-side de HTML → verificar con dry-run del loader antes de aplicar por sitio.
