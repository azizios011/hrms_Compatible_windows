import os

import frappe


def get_custom_module_names() -> list[str]:
	base_dir = os.path.dirname(os.path.abspath(__file__))
	modules = []
	for name in sorted(os.listdir(base_dir)):
		if name in ("__pycache__", "__init__.py", "setup.py", "dashboard_stubs.py") or name.startswith("."):
			continue
		full_path = os.path.join(base_dir, name)
		if os.path.isdir(full_path) and os.path.isfile(os.path.join(full_path, "__init__.py")):
			label = name.replace("_", " ").replace("-", " ").title()
			modules.append(label)
	return modules


def fix_workspace_hierarchy():
	for module_label in get_custom_module_names():
		if not frappe.db.exists("Workspace", {"module": module_label, "name": module_label}):
			continue

		workspaces = frappe.get_all(
			"Workspace",
			filters={"module": module_label},
			fields=["name", "parent_page"],
		)
		for ws in workspaces:
			if ws.name == module_label:
				continue
			if ws.parent_page != module_label:
				doc = frappe.get_doc("Workspace", ws.name)
				doc.parent_page = module_label
				doc.save(ignore_permissions=True)


def clear_module_map_cache():
	"""Clear Redis-cached app_modules so newly added custom_modules/ folders are
	picked up cleanly by the next migrate."""
	frappe.cache.delete_value("app_modules")
	frappe.cache.delete_value("installed_app_modules")


def force_reload_custom_workspaces():
	"""Force-reload each custom module workspace fixture from disk on install/migrate."""
	for module_label in get_custom_module_names():
		module_name = frappe.scrub(module_label)
		if not frappe.db.exists("Workspace", module_label):
			continue
		try:
			frappe.reload_doc(module_name, "workspace", module_name, force=True)
		except OSError:
			continue
	frappe.db.commit()


def after_install():
	force_reload_custom_workspaces()
	fix_workspace_hierarchy()
	clear_module_map_cache()


def after_migrate():
	force_reload_custom_workspaces()
	fix_workspace_hierarchy()
	clear_module_map_cache()
