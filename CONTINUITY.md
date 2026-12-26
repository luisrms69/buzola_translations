# CONTINUITY.md — buzola_translations (Buzola Customizations)

**Fecha:** 2026-12-26
**Rama activa:** `fix/loader-selective-update` (`version-16` es la protegida)
**Tarea actual:** Corrección v0.6.0 — **actualización selectiva del loader** preservando modificaciones locales. Implementación y verificaciones cerradas; **en gate `pr-ready` de `/ship` (sin push aún)**.

---

## Recuperación rápida

Estoy trabajando en:
Ampliar `customizations/loader.py` para distribuir actualizaciones de los Email Template estándar **sin
pisar las modificaciones locales** del cliente. Clasificación por hash canónico en 5 escenarios. Mecanismo
único con **dry-run por defecto** y `apply=True` explícito. Ver [[adr-0003]] (`docs/adr/0003`).

Objetivo inmediato:
Completar `/ship pr` v0.6.0 tras autorización del gate `pr-ready` (push + PR a `version-16`).

Criterio de avance:
5 escenarios validados, dry-run sin escrituras, ruff + mkdocs --strict verdes.

---

## Estado actual

### Ya cerrado
- `loader.py` reescrito: `load(apply=False)` dry-run (sin escrituras) / `load(apply=True)` aplica. Hash
  canónico sobre subject/reference_doctype/use_html/response_html/response (normaliza solo bordes/CRLF).
- `customizations/standard_versions.json`: registro de hashes estándar (empieza 0.5.0), contenido en la app.
- 5 escenarios: instalar / omitir / actualizar / proteger / no tocar.
- Verificación 1 (normalización): diferencias internas de HTML/Jinja/espacios/texto → hash distinto → se conserva (protegida). Solo CRLF/bordes/`use_html` tipo/`None vs ''` colapsan.
- Verificación 2 (aislada, sin BD): dry-run → 0 insert/save/delete/commit; apply → insert solo en create, save solo en update, commit=1; unchanged/protected/ajena intactas; nunca delete.
- Dry-run integración read-only en sitio local: 10→10 Email Templates (0 escrituras).
- Docs: ADR-0003, docs/usuario+tecnico, INVENTARIO, CLAUDE, CHANGELOG (0.6.0), nav. `mkdocs --strict` OK.
- Bump 0.5.0 → 0.6.0.

### Pendiente inmediato
1. Autorizar el gate `pr-ready` → push + PR a `version-16`.
2. Tras merge: `/ship comentario-pr`, `/ship merge`, `/ship release` v0.6.0 (tag+Release).

### No repetir
- No modificar las 8 plantillas aprobadas, SIS, overrides ni traducciones.
- No usar fixtures para Email Templates; no DocTypes/interfaces/hooks de escritura.
- No repetir pruebas de envío de correo.

---

## Decisiones vigentes
- **Fuente del contenido estándar vigente = el JSON del catálogo** (hash en runtime). Las versiones
  anteriores viven en `standard_versions.json`. **Mantenimiento por release:** al cambiar una plantilla,
  añadir el hash de la versión anterior (no borrar previos) antes de publicar el nuevo JSON.
- **Dry-run es el default**; la instalación ahora exige `--kwargs "{'apply': True}"`.
- Preservar ediciones del cliente es prioritario: ante cualquier diferencia no reconocida como estándar
  → proteger (no tocar). Ver [[loader-selective-update]].

## Archivos relevantes ahora
- `buzola_translations/customizations/loader.py` · `standard_versions.json` · `INVENTARIO.md`.
- `docs/adr/0003-actualizacion-selectiva-del-loader.md`.

## Riesgos / cuidados
- Normalización server-side de Frappe sobre HTML podría, en casos extremos, hacer que una recién instalada
  no reproduzca byte a byte el JSON → verificar con dry-run antes de aplicar en cada sitio.
- Homologación Actiglobal (staging/prod) pendiente y aparte; no tocar staging/producción.

## Información faltante
- Autorización del gate `pr-ready` para push + PR.
