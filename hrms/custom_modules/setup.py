import os

import frappe
from frappe.utils import now_datetime


def get_custom_module_names() -> list[str]:
	base_dir = os.path.dirname(os.path.abspath(__file__))
	modules = []
	for name in sorted(os.listdir(base_dir)):
		if name in ("__pycache__", "__init__.py", "setup.py", "dashboard_stubs.py", "module_access.py") or name.startswith("."):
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


def _upsert_sf_user(user_doc) -> None:
	if not frappe.db.exists("DocType", "SF User"):
		return
	if not user_doc or user_doc.name == "Guest" or user_doc.user_type != "System User":
		return
	email = (user_doc.email or "").strip().lower()
	if not email:
		return
	if frappe.db.exists("SF User", email):
		frappe.db.set_value("SF User", email, "frappe_user_id", user_doc.name, update_modified=False)
		return

	sf_user = frappe.get_doc(
		{
			"doctype": "SF User",
			"email": email,
			"full_name": user_doc.full_name or user_doc.first_name or email,
			"first_name": user_doc.first_name or "",
			"last_name": user_doc.last_name or "",
			"source": "System Auth",
			"status": "Active" if user_doc.enabled else "Disabled",
			"password_set": 1,
			"frappe_user_id": user_doc.name,
			"created_on": user_doc.creation or now_datetime(),
		}
	)
	sf_user.flags.ignore_permissions = True
	sf_user.flags.from_portal_signup = True
	sf_user.insert()


def sync_system_users_to_sf():
	"""Mirror all Frappe System Users (Administrator, site creator, etc.) into SF User."""
	if not frappe.db.exists("DocType", "SF User"):
		return
	system_users = frappe.get_all(
		"User",
		filters={"user_type": "System User"},
		fields=["name", "email", "full_name", "first_name", "last_name", "enabled", "user_type", "creation"],
	)
	for u in system_users:
		_upsert_sf_user(u)
	frappe.db.commit()


def on_core_user_sync(doc, method: str | None = None):
	if frappe.flags.in_migrate or frappe.flags.in_install:
		return
	_upsert_sf_user(doc)


def after_install():
	force_reload_custom_workspaces()
	fix_workspace_hierarchy()
	sync_system_users_to_sf()
	clear_module_map_cache()


def after_migrate():
	force_reload_custom_workspaces()
	fix_workspace_hierarchy()
	sync_system_users_to_sf()
	clear_module_map_cache()
