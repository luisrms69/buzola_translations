# Copyright (c) 2026, Consultoria en Negocios y Aplicaciones
# For license information, please see license.txt

"""Cargador explícito de plantillas institucionales (Buzola Customizations).

Distribuye los `Email Template` versionados en `customizations/email_templates/**.json`
usando la API nativa de Frappe, con **actualización selectiva** que preserva las
modificaciones locales de cada cliente. Clasifica cada plantilla del catálogo en uno de
cinco escenarios (ver `docs/adr/0003`):

  1. Inexistente en el sitio                  -> INSTALAR (crear).
  2. Idéntica a la versión estándar ACTUAL    -> OMITIR (sin cambios).
  3. Idéntica a una versión estándar ANTERIOR -> ACTUALIZAR a la actual.
  4. Con modificaciones locales               -> CONSERVAR y REPORTAR (protegida).
  5. Ajena al catálogo institucional          -> NO TOCAR (el loader solo itera el catálogo).

La identidad "estándar" se decide por hash canónico del contenido (subject, reference_doctype,
use_html, response_html, response). La versión ACTUAL se computa en runtime desde el propio JSON;
las versiones ANTERIORES conocidas viven en `standard_versions.json` (contenido en la app, sin
dependencias externas ni consultas a GitHub en ejecución).

Un único mecanismo con dos modalidades:

    # dry-run (por defecto): NO escribe en BD, solo reporta qué haría
    bench --site <site> execute buzola_translations.customizations.loader.load

    # aplicación explícita: crea/actualiza según la clasificación
    bench --site <site> execute buzola_translations.customizations.loader.load --kwargs "{'apply': True}"

Sin DocTypes propios, sin fixtures, sin hooks de escritura automática, sin mecanismos paralelos.
"""

import hashlib
import json
import os

import frappe

APP = "buzola_translations"
TEMPLATES_SUBPATH = ("customizations", "email_templates")
REGISTRY_SUBPATH = ("customizations", "standard_versions.json")


def _canonical_hash(rec):
	"""Hash canónico, estable e insensible a formato, del contenido de una plantilla.

	Acepta tanto el dict del JSON del catálogo como un `Email Template` (doc) de Frappe:
	ambos exponen los mismos atributos. Normaliza saltos de línea y espacios de borde para
	que diferencias de formato no se confundan con modificaciones locales.
	"""

	def _get(key):
		if isinstance(rec, dict):
			value = rec.get(key)
		else:
			value = getattr(rec, key, None)
		return value

	payload = {
		"subject": (_get("subject") or "").replace("\r\n", "\n").strip(),
		"reference_doctype": _get("reference_doctype") or "",
		"use_html": int(_get("use_html") or 0),
		"response_html": (_get("response_html") or "").replace("\r\n", "\n").strip(),
		"response": (_get("response") or "").replace("\r\n", "\n").strip(),
	}
	blob = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
	return hashlib.sha256(blob).hexdigest()


def _iter_template_files():
	base = frappe.get_app_path(APP, *TEMPLATES_SUBPATH)
	for root, _dirs, files in os.walk(base):
		for filename in sorted(files):
			if filename.endswith(".json"):
				yield os.path.join(root, filename)


def _load_registry():
	"""Versiones estándar conocidas por plantilla: {name: set(sha256)}. Contenido en la app."""
	path = frappe.get_app_path(APP, *REGISTRY_SUBPATH)
	try:
		with open(path, encoding="utf-8") as fh:
			data = json.load(fh)
	except FileNotFoundError:
		return {}
	known = {}
	for name, versions in (data.get("templates") or {}).items():
		known[name] = {entry["sha256"] for entry in versions if entry.get("sha256")}
	return known


def _classify(current_hash, known_hashes, exists, db_hash):
	"""Devuelve el escenario para una plantilla del catálogo.

	`known_hashes` son las versiones estándar ANTERIORES registradas; la ACTUAL (`current_hash`,
	computada desde el JSON) se considera siempre estándar vigente.
	"""
	all_standard = set(known_hashes) | {current_hash}
	if not exists:
		return "create"
	if db_hash == current_hash:
		return "unchanged"
	if db_hash in all_standard:
		# Idéntica a una versión estándar anterior -> se puede actualizar sin pisar trabajo local.
		return "update"
	# No coincide con ninguna versión estándar conocida -> hay modificaciones locales.
	return "protected"


def _apply_doc_fields(doc, rec):
	doc.subject = rec["subject"]
	doc.reference_doctype = rec.get("reference_doctype")
	doc.use_html = rec.get("use_html", 1)
	doc.response_html = rec.get("response_html", "")
	doc.response = rec.get("response", "")


def load(apply=False):
	"""Instala/actualiza selectivamente los Email Template del catálogo.

	apply=False (por defecto): DRY-RUN — no escribe en BD; solo clasifica y reporta.
	apply=True: aplica (crea y actualiza) según la clasificación. NUNCA toca plantillas con
	modificaciones locales (protegidas) ni plantillas ajenas al catálogo.
	"""
	registry = _load_registry()

	created, updated, unchanged, protected = [], [], [], []

	for path in _iter_template_files():
		with open(path, encoding="utf-8") as fh:
			rec = json.load(fh)

		name = rec["name"]
		current_hash = _canonical_hash(rec)
		known_hashes = registry.get(name, set())

		exists = bool(frappe.db.exists("Email Template", name))
		db_doc = frappe.get_doc("Email Template", name) if exists else None
		db_hash = _canonical_hash(db_doc) if exists else None

		scenario = _classify(current_hash, known_hashes, exists, db_hash)

		if scenario == "create":
			if apply:
				doc = frappe.get_doc({"doctype": "Email Template", "name": name})
				_apply_doc_fields(doc, rec)
				doc.insert()
			created.append(name)
		elif scenario == "update":
			if apply:
				_apply_doc_fields(db_doc, rec)
				db_doc.save()
			updated.append(name)
		elif scenario == "unchanged":
			unchanged.append(name)
		else:  # protected
			protected.append(name)

	if apply:
		frappe.db.commit()

	mode = "APLICADO" if apply else "DRY-RUN (sin escrituras)"
	report = {
		"mode": mode,
		"created": created,
		"updated": updated,
		"unchanged": unchanged,
		"protected": protected,
	}
	frappe.msgprint(
		frappe._(
			"[{0}] creadas: {1} · actualizadas: {2} · sin cambios: {3} · protegidas (mod. local): {4}"
		).format(mode, len(created), len(updated), len(unchanged), len(protected))
	)
	if protected:
		frappe.msgprint(
			frappe._("Protegidas por contener modificaciones locales (no se tocan): {0}").format(
				", ".join(protected)
			)
		)
	return report
