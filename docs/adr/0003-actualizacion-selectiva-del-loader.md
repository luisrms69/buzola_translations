# ADR-0003 — Actualización selectiva del loader preservando modificaciones locales

- **Estado:** **Aceptado** — implementado en la rama `fix/loader-selective-update` (release objetivo 0.6.0).
- **Fecha:** 2026-12-26
- **Relación:** complementa [ADR-0002](0002-ampliacion-a-app-de-personalizaciones.md) (ampliación a
  personalizaciones y carga explícita). No lo supersede: el loader sigue siendo explícito, por sitio,
  con API nativa y sin fixtures.

## Contexto

El loader de v0.5.0 era **insert-if-absent**: creaba las plantillas inexistentes pero **no podía
distribuir actualizaciones** de una plantilla estándar ya instalada. Al evolucionar el catálogo (p. ej.
corregir la redacción de una GAS), los sitios que ya tenían la versión anterior **no recibían la mejora**,
y hacerlo "a lo bruto" (sobrescribir) **pisaría las modificaciones locales** legítimas del cliente — que la
política del proyecto exige preservar.

Se necesita distinguir, por plantilla y por sitio, entre "es una versión estándar anterior que conviene
actualizar" y "el cliente la modificó y no debe tocarse", **sin** depender de archivos externos ni de
consultas a GitHub en ejecución, y **sin** introducir DocTypes, fixtures, interfaces ni mecanismos
paralelos.

## Decisión

Ampliar **exclusivamente** `customizations/loader.py` para hacer **actualización selectiva** basada en el
**hash canónico del contenido** de cada plantilla. Cinco escenarios, por plantilla y sitio:

| # | Situación | Acción |
|---|---|---|
| 1 | Inexistente en el sitio | **Instalar** (crear) |
| 2 | Idéntica a la versión estándar **actual** | **Omitir** (sin cambios) |
| 3 | Idéntica a una versión estándar **anterior** | **Actualizar** a la actual |
| 4 | Con **modificaciones locales** (no coincide con ninguna versión estándar conocida) | **Conservar y reportar** (protegida) |
| 5 | **Ajena** al catálogo institucional | **No tocar** (el loader solo itera el catálogo) |

### Hash canónico
`sha256` sobre `{subject, reference_doctype, use_html, response_html, response}`, normalizando saltos de
línea y espacios de borde para que diferencias de **formato** no se confundan con modificaciones. Se aplica
igual al JSON del catálogo y al `Email Template` leído de BD.

### Versiones estándar conocidas (contenidas en la app)
- La versión **actual** se computa en runtime desde el propio JSON del catálogo (fuente de verdad del
  contenido vigente).
- Las versiones **anteriores** viven en `customizations/standard_versions.json` (dentro de la app), que
  registra el `sha256` de cada versión estándar publicada, **comenzando por `0.5.0`**.
- **Mantenimiento:** al cambiar el contenido de una plantilla en un nuevo release, se **añade** al registro
  el hash de la versión anterior (no se borra ningún hash previo) antes de publicar el nuevo JSON. Así un
  sitio con la versión anterior entra al escenario 3 (actualizar) y uno con ediciones locales al 4 (proteger).

### Mecanismo único, dos modalidades
Un solo punto de entrada `loader.load`:
- **`apply=False` (por defecto): DRY-RUN** — no escribe en BD; solo clasifica y reporta.
- **`apply=True`: aplicación explícita** — crea y actualiza según la clasificación; **nunca** toca
  plantillas protegidas (escenario 4) ni ajenas (escenario 5).

Reporta siempre: **creadas · actualizadas · sin cambios · protegidas**.

## Consecuencias

- **Positivas:** distribuye mejoras del catálogo de forma segura; preserva por defecto el trabajo local;
  idempotente; auditable (dry-run previo); contenido 100 % en la app (sin dependencias externas ni red en
  ejecución); conserva API nativa, sin fixtures ni DocTypes.
- **Limitaciones aceptadas:**
  - La detección de "estándar vs. local" depende de que el **registro** se mantenga al día en cada release
    (disciplina de mantenimiento documentada arriba y en `INVENTARIO.md`).
  - Normalizaciones server-side de Frappe sobre campos HTML podrían, en casos extremos, hacer que una
    plantilla recién instalada no reproduzca byte a byte el JSON; la normalización de formato del hash lo
    mitiga. Verificable en sitio de prueba con el dry-run antes de aplicar.
  - El **cambio de default a dry-run** modifica el comportamiento del comando previo: la instalación ahora
    exige `--kwargs "{'apply': True}"` (ver manual de usuario y procedimiento de homologación).

## Alternativa descartada

**Sobrescritura incondicional** (pisar siempre con el estándar) — descartada por violar la preservación de
las modificaciones locales del cliente. **Fixtures de Email Template** — descartada por la política del
proyecto (los Email Template son editables por el cliente y no deben revertirse en cada `migrate`).
