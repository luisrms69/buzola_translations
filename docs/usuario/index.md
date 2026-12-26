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

### Instalación / actualización por sitio (explícita, con dry-run)

La carga de plantillas **no** es automática y **preserva las modificaciones locales** del cliente. Un único
mecanismo con dos modalidades (ver [ADR-0003](../adr/0003-actualizacion-selectiva-del-loader.md)):

```bash
# 1) DRY-RUN (por defecto): NO escribe; reporta qué crearía/actualizaría/omitiría/protegería
bench --site <site> execute buzola_translations.customizations.loader.load

# 2) Aplicación explícita: crea e actualiza según la clasificación
bench --site <site> execute buzola_translations.customizations.loader.load --kwargs "{'apply': True}"
```

El loader clasifica cada plantilla del catálogo: **inexistente** → instala · **igual a la versión estándar
actual** → omite · **igual a una versión estándar anterior** → actualiza · **con modificaciones locales** →
**conserva y reporta** (protegida) · **ajena al catálogo** → no la toca. Reporta: creadas · actualizadas ·
sin cambios · protegidas.

> ℹ️ Solo la modalidad **`apply: True`** escribe en la base de datos. Ejecutar siempre primero el **dry-run**
> y luego aplicar con autorización, en el sitio correcto.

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
