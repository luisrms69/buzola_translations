# Manual de usuario

Esta app **no tiene interfaz propia**. Actúa como capa institucional sobre Frappe/ERPNext: aplica
traducciones y distribuye personalizaciones de correo. Las dos capacidades se activan por separado.

## 1) Traducciones

Los textos de Frappe/ERPNext/HRMS/Helpdesk/CRM aparecen con la traducción local aprobada cuando el
idioma del sitio o del usuario es español.

1. Instalar la app en el sitio **después** de las apps base (debe quedar la **última** en
   `installed_apps` para que su overlay prevalezca).
2. Compilar el catálogo: `bench compile-po-to-mo --app buzola_translations`.
3. `bench build --app buzola_translations` y `bench --site <site> clear-cache`.

## 2) Personalizaciones de correo (Email Templates)

Plantillas institucionales de correo con identidad corporativa **dinámica** (nombre del ERP, compañía y
logo se leen de la configuración del sitio; no hay datos de cliente fijos). Incluye componentes de
encabezado/firma (SIS), plantillas de acceso (ACC) y de comprobación de gastos (GAS), más overrides de
las invitaciones de usuario y del pie de correo. Inventario completo:
`buzola_translations/customizations/INVENTARIO.md`.

### Instalación por sitio (explícita)

La instalación de plantillas **no** es automática: se ejecuta una vez por sitio y **nunca sobrescribe**
plantillas que el cliente ya haya creado o editado (insert-if-absent):

```bash
bench --site <site> execute buzola_translations.customizations.loader.load
```

> ℹ️ **Escribe en la base de datos del sitio** (crea registros `Email Template` faltantes). Ejecutar solo
> con autorización, en el sitio correcto.

### Después de instalar (vinculación manual)

El loader crea las plantillas pero **no** las asigna. La vinculación es manual y por sitio:

- **ACC** (bienvenida / recuperación): asignar en **System Settings** las plantillas de correo
  correspondientes.
- **GAS** (comprobación de gastos): asignar en el campo `email_template` de las **Notification**
  respectivas, conservando sus eventos, condiciones, remitentes y destinatarios.

### Aviso automático de entorno de pruebas

En sitios de staging/desarrollo (detección por URL), los correos incluyen automáticamente un aviso de
"entorno de pruebas". En producción no aparece. No requiere configuración.

### Limitaciones conocidas

- Los avisos de respaldo de la app `offsite_backups` (Backup Upload Successful/Failed) **no** se
  personalizan en asunto/cuerpo (ver [documentación técnica](../tecnico/index.md)); solo reciben el pie de
  confidencialidad y el aviso de entorno.
