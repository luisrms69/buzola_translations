# CLAUDE.md — buzola_translations

Las reglas globales del ecosistema están en `frappe-infrastructure/.claude/CLAUDE.md` y en los
CLAUDE.md de `~/.claude` y del bench (`<bench-path>/.claude`). Este archivo solo añade contexto local.

## Qué es esta app

App transversal (**nombre visible "Buzola Customizations"**, nombre técnico `buzola_translations` — se
conserva) que superpone una **capa institucional Buzola** sobre las apps del ecosistema (frappe, erpnext,
hrms, helpdesk, crm y futuras) **sin modificarlas ni forkearlas**. Dos dominios independientes:

1. **Traducciones** — catálogo local español (México) vía un `.po` propio en `buzola_translations/locale/`
   (ver `docs/adr/0000`).
2. **Personalizaciones institucionales** — `Email Template` **nativos** (carpeta `customizations/`) y
   overrides de comunicaciones nativas (carpeta `templates/`), con identidad corporativa **dinámica**
   (ver `docs/adr/0002`).

**No** crea DocTypes, dashboards ni interfaz. **No** copia los `es.po` de terceros al repo. **No** usa
fixtures ni escrituras automáticas en `migrate`/`after_install`: la instalación/actualización de plantillas
es **explícita** por sitio (`customizations/loader.py`), con **actualización selectiva** (dry-run por
defecto) que **preserva las modificaciones del cliente** (ver `docs/adr/0003`).

## Estado

- **Versión:** 0.5.0.
- **Rama protegida:** `version-16` (estándar Frappe; PR siempre a `version-16`).
- **Fuente rectora:** `frappe-infrastructure/projects/buzola_translations/plan-rector.md`.
- **Plan de trabajo activo:** `working_docs/active/`.
- **Decisiones técnicas:** `docs/adr/0000` (traducciones) · `docs/adr/0002` (personalizaciones).
- **Inventario y estándar de personalizaciones:** `buzola_translations/customizations/INVENTARIO.md` ·
  `buzola_translations/customizations/ESTANDAR_REDACCION.md`.

## Apps objetivo (bench v16) y catálogos

| App | Versión | Rama | `es.po` |
|---|---|---|---|
| frappe | 16.26.3 | version-16 | `apps/frappe/frappe/locale/es.po` |
| erpnext | 16.27.0 | version-16 | `apps/erpnext/erpnext/locale/es.po` |
| hrms | 16.12.2 | version-16 | `apps/hrms/hrms/locale/es.po` |
| helpdesk | 1.28.1 | main | `apps/helpdesk/helpdesk/locale/es.po` |
| crm | 2.0.0-dev | develop | `apps/crm/crm/locale/es.po` |

## Reglas locales

- El destino final del catálogo es `buzola_translations/locale/es.po`. **No** editar los
  `es.po` de las apps de terceros.
- Toda escritura en BD, `install-app`, `bench migrate` → avisar y esperar autorización.
- Scripts auxiliares de auditoría van en `scripts/` (consumen salidas de bench, no reimplementan
  el extractor). Los temporales de una sola vez, en `one_offs/` (no versionado).
- Los archivos grandes de revisión humana van en `review/` (CSV UTF-8, ≤6 archivos).
- **Personalizaciones:** los `Email Template` son **nativos**; se versionan como JSON en
  `customizations/email_templates/**` y se instalan/actualizan solo con `loader.load` (explícito, por sitio,
  **actualización selectiva** que preserva modificaciones locales — ver `docs/adr/0003`). Modalidades:
  `apply=False` (dry-run, sin escrituras) y `apply=True`. **No** convertir a fixtures, **no** cargar en
  `migrate`/`after_install`, **no** pisar modificaciones locales. Versiones estándar anteriores en
  `customizations/standard_versions.json` (mantener al día por release: añadir el hash previo, no borrar).
  Identidad institucional **siempre dinámica** (sin nombres, correos, logos ni sitios fijos en el repo).

## Antes de cada PR

- [ ] `ruff` y `ruff format` sobre `.py`
- [ ] `/doc-review` (hay `docs/` y `mkdocs.yml`)
- [ ] Catálogo `.po` compila y sobrescribe (prueba mínima verde)
- [ ] Sin modificaciones a apps de terceros
- [ ] CONTINUITY.md actualizado (`/update-continuity`)
