# Estándar de redacción — plantillas institucionales (Buzola Customizations)

Criterio permanente para **todas** las futuras plantillas institucionales (Email Templates,
overrides de plantillas nativas, componentes SIS). Aprobado el 2026-12-25.

## Principios de contenido

1. **Identificar claramente quién debe actuar** (empleado, aprobador, Finanzas, etc.).
2. **Indicar qué acción se espera** del destinatario.
3. **Precisar qué campo debe modificar** y si corresponde **guardar, aprobar, rechazar o validar
   (Submit)** el documento — usando las etiquetas reales implementadas.
4. **Distinguir las responsabilidades** de cada participante.
5. **Indicar cuándo no se requiere ninguna acción adicional.**
6. Redacción **profesional, natural y concisa**.
7. **No** convertir los correos en instructivos detallados.
8. **No** introducir acciones que no correspondan al proceso realmente implementado.

## Verificación obligatoria antes de aprobar una plantilla

- Usar **exclusivamente** campos dinámicos verificados contra el DocType/metadata real (v16).
- Confirmar que las instrucciones coinciden con los **campos, etiquetas y acciones** implementados.
- No inventar campos (p. ej. "motivo de rechazo" inexistente) ni usar campos con otro propósito.
- Para importes: respetar la **moneda efectiva** del documento; no sumar importes de monedas distintas.
- No afirmar estados que los datos no acreditan (p. ej. "liquidado"/"saldado").

## Composición institucional (reutilizar, no reinventar)

- **Encabezado/logo/compañía:** componente `SIS - Encabezado institucional` (dinámico por `Company`).
- **Firma:** componente `SIS - Firma personalizada` (institucional en eventos automáticos).
- **Pie de confidencialidad:** **nativo por sitio** (`System Settings.email_footer_address` o
  `Email Account.footer`); no se incorpora al repositorio.
- **Aviso de entorno de pruebas:** automático vía override de `email_footer.html` (sin config por sitio).
- **Nombre superior del ERP (masthead):** `Website Settings.app_name` (config nativa por sitio).
