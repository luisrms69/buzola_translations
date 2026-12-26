# Buzola Customizations

App transversal que superpone una **capa institucional Buzola** sobre las apps del ecosistema
Frappe/ERPNext **sin modificarlas ni forkearlas**. Nombre técnico: `buzola_translations` (se conserva).
Cubre dos dominios independientes:

1. **Traducciones** — catálogo local en español (México) vía un `.po` propio ([ADR-0000](adr/0000-estado-inicial-app.md)).
2. **Personalizaciones institucionales** — plantillas de correo (`Email Template` nativos) y overrides de
   comunicaciones nativas, con identidad corporativa dinámica ([ADR-0002](adr/0002-ampliacion-a-app-de-personalizaciones.md)).

- **Manual de usuario:** cómo activar el catálogo y cómo instalar las plantillas por sitio.
- **Documentación técnica:** mecanismo de sobrescritura de traducciones y de personalizaciones.
- **ADR:** decisiones arquitectónicas permanentes.

El gobierno del proyecto (propósito, alcance, exclusiones, criterios de terminación) vive en
el documento rector: `frappe-infrastructure/projects/buzola_translations/plan-rector.md`.
