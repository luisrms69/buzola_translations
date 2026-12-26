# Copyright (c) 2026, Consultoria en Negocios y Aplicaciones
# For license information, please see license.txt

"""Cargador explícito de plantillas institucionales (Buzola Customizations).

Lee los Email Template versionados en `customizations/email_templates/**.json`
y crea ÚNICAMENTE los registros inexistentes (insert-if-absent), usando la API
nativa de Frappe. NO sobrescribe ni modifica registros existentes.

Invocación explícita (nunca automática, nunca en migrate):

    bench --site <site> execute buzola_translations.customizations.loader.load

Sin DocTypes propios, sin manifiestos, sin hashes, sin sincronización. La edición
posterior de cada plantilla se hace desde el DocType nativo `Email Template`.
"""

import json
import os

import frappe

APP = "buzola_translations"
TEMPLATES_SUBPATH = ("customizations", "email_templates")


def _iter_template_files():
	base = frappe.get_app_path(APP, *TEMPLATES_SUBPATH)
	for root, _dirs, files in os.walk(base):
		for filename in sorted(files):
			if filename.endswith(".json"):
				yield os.path.join(root, filename)


def load():
	"""Crea los Email Template faltantes. Idempotente. Devuelve creados/omitidos."""
	created, skipped = [], []

	for path in _iter_template_files():
		with open(path, encoding="utf-8") as fh:
			rec = json.load(fh)

		name = rec["name"]
		if frappe.db.exists("Email Template", name):
			skipped.append(name)
			continue

		doc = frappe.get_doc(
			{
				"doctype": "Email Template",
				"name": name,
				"subject": rec["subject"],
				"reference_doctype": rec.get("reference_doctype"),
				"use_html": rec.get("use_html", 1),
				"response_html": rec.get("response_html", ""),
				"response": rec.get("response", ""),
			}
		)
		doc.insert()
		created.append(name)

	frappe.db.commit()
	frappe.msgprint(
		frappe._("Plantillas creadas: {0} · omitidas (ya existían): {1}").format(len(created), len(skipped))
	)
	return {"created": created, "skipped": skipped}
