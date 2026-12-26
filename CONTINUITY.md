# CONTINUITY.md — buzola_translations (Buzola Customizations)

**Fecha:** 2026-12-25
**Rama activa:** `feat/customizations-email-templates` (`version-16` es la protegida)
**Tarea actual:** Primer paquete de **personalizaciones institucionales de correo** (SIS/ACC/GAS + overrides nativos). Verificación cerrada; **rama lista para `/ship`, sin ejecutarlo todavía**.

---

## Recuperación rápida

Estoy trabajando en:
Ampliación de `buzola_translations` a app transversal **Buzola Customizations** (nombre técnico se conserva).
Distribuye Email Templates y overrides de plantillas de correo **nativas** de Frappe/ERPNext, con identidad
institucional **100% dinámica** (sin datos de cliente en el repo).

Plan que estoy siguiendo:
Continuidad aprobada por el usuario (sesión actual). Fuente rectora:
`frappe-infrastructure/projects/buzola_translations/plan-rector.md`. Inventario: `customizations/INVENTARIO.md`.
Estándar de redacción: `customizations/ESTANDAR_REDACCION.md`.

Objetivo inmediato:
Publicar el conjunto aprobado por `/ship` **cuando el usuario lo autorice expresamente**. Después, investigar e
implementar (en turno aparte) la familia **SIS — Avisos de respaldos** (Backup Upload Successful/Failed).

Criterio de avance:
Reporte de preparación aprobado; `ruff`/`ruff format` verdes en `.py`; empaquetado confirmado; CONTINUITY al día.

---

## Estado actual

### Ya cerrado
- **Catálogo (loader explícito, insert-if-absent):** 2 SIS, 2 ACC, 4 GAS (3 `Expense Claim` + 1 `Payment Entry`).
- **Overrides de plantilla nativa:** 3 invitaciones + footer (`email_footer.html`) + aviso de entorno (`environment_notice.html`).
- **Verificación de lectura (a–h) aprobada:** alcance limpio, sin tocar `facturacion_mexico`, sin fixtures/after_install/after_migrate/doc_events/boot, sin datos de cliente, todo dinámico.
- **`ruff format` aplicado a `loader.py`** (único reformateo; sin autofixes funcionales). `ruff check` verde.
- **Empaquetado confirmado:** 13 archivos de datos (8 JSON + 5 HTML) viajan en git (ninguno gitignored) y residen dentro del paquete importable `buzola_translations/`; `.pyc` ignorados.

### En progreso
- (nada de código) — a la espera de autorización para `/ship`.

### Pendiente inmediato
1. **Esperar autorización expresa del usuario para `/ship`** (commit → push → PR a `version-16`). No ejecutar antes.
2. Tras publicar: investigación (solo lectura, ya en curso) y propuesta de **SIS — Avisos de respaldos**.
3. Vinculación posterior por sitio (manual): ACC en System Settings y GAS en `Notification.email_template` (las 4 Notification ya existen en el entorno de staging del cliente de gastos; conservar eventos/condiciones/remitentes/destinatarios).

### No repetir
- No repetir las pruebas HTML/EML ya validadas (ACC/GAS) ni reabrir investigaciones cerradas.
- No crear otra app ni cambiar el nombre técnico `buzola_translations`.
- No asignar automáticamente plantillas (ACC en System Settings / GAS en Notification): la instalación es explícita por sitio.
- No incorporar masivamente plantillas de ejercicios anteriores no aprobadas.

---

## Decisiones vigentes
- **Nombre visible** = "Buzola Customizations"; **técnico** = `buzola_translations` (invariable).
- **Identidad institucional dinámica:** nombre del ERP = `Website Settings.app_name`; compañía/`default_company` y `company_logo`; firma/encabezado = componentes SIS; confidencialidad = pie nativo; aviso de pruebas = componente SIS autodetectado por URL.
- **Loader** = explícito, idempotente, insert-if-absent; **nunca** en migrate/after_install; no sobrescribe lo que edite el cliente.
- **Overrides de invitación degradan con gracia:** si SIS no existe, `frappe.db.get_value(...)` → `None` → bloque `{% if %}` omitido → se ejecuta el `{% include "frappe/..." %}` nativo. Sin error.
- **⚠️ `buzola_translations` debe ser la ÚLTIMA en `installed_apps`** (decisión del trabajo de locale, sigue vigente): el overlay de traducciones se sobrescribe si otra app queda después. Orden correcto: `[frappe, erpnext, hrms, crm, buzola_translations]`.

---

## Archivos relevantes ahora

### Leer primero
- `customizations/INVENTARIO.md` (mapa de componentes) · `customizations/ESTANDAR_REDACCION.md`.
- `customizations/loader.py` (carga explícita).

### Probablemente editar (próxima familia: avisos de respaldos)
- Nuevos `customizations/email_templates/sis/` + plantilla/override en `templates/emails/` (aún no creados).

### No tocar
- `locale/es.po` (generado) y pipeline de scripts de traducción (fuera de esta tarea).
- Código nativo de Frappe/ERPNext/HRMS. Apps de terceros. `facturacion_mexico`.

---

## Riesgos / cuidados
- Publicar solo con autorización expresa por paso; `/ship` aún **no** autorizado.
- Avisos de respaldos: NO afirmar que un respaldo es restaurable solo porque la transferencia fue exitosa; NO exponer credenciales/secretos en el detalle del error.
- `suspend_email_queue=1` en el sitio de pruebas (envío real bloqueado durante QA).

## Información faltante
- Autorización del usuario para `/ship`.
- Diseño final de los avisos de respaldos (pendiente de propuesta e implementación en turno posterior).
