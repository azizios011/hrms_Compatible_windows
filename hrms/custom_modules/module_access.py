import frappe
from frappe.modules.utils import get_custom_modules


def _custom_module_set(app_name: str) -> set[str]:
	try:
		return {label for label, _suffix in get_custom_modules(app_name)}
	except Exception:
		return set()


def get_allowed_modules_for_scope(scope: str) -> list[dict]:
	"""Return module definitions available for checkbox assignment in an Employee workspace."""
	rows = frappe.get_all(
		"Module Def",
		fields=["name", "app_name"],
		order_by="app_name asc, name asc",
	)
	if scope == "erpnext_custom":
		allowed = _custom_module_set("erpnext")
		return [
			{"module_name": r.name, "app_name": r.app_name, "is_custom_module": 1}
			for r in rows
			if r.app_name == "erpnext" and r.name in allowed
		]
	if scope == "books_custom":
		allowed = _custom_module_set("frappe_books")
		return [
			{"module_name": r.name, "app_name": r.app_name, "is_custom_module": 1}
			for r in rows
			if r.app_name == "frappe_books" and r.name in allowed
		]
	# "all": System Framework sees every module across every installed app (custom + standard)
	custom_cache: dict[str, set[str]] = {}
	out = []
	for r in rows:
		if r.app_name not in custom_cache:
			custom_cache[r.app_name] = _custom_module_set(r.app_name)
		out.append(
			{
				"module_name": r.name,
				"app_name": r.app_name,
				"is_custom_module": 1 if r.name in custom_cache[r.app_name] else 0,
			}
		)
	return out


@frappe.whitelist()
def fetch_scope_modules(scope: str) -> list[dict]:
	"""Whitelisted helper for the Employee form 'Reload Modules' button."""
	if scope not in ("all", "erpnext_custom", "books_custom"):
		return []
	return get_allowed_modules_for_scope(scope)


def populate_module_rows(doc, scope: str) -> None:
	"""Ensure doc.module_access contains all allowed modules without losing checked state."""
	allowed = get_allowed_modules_for_scope(scope)
	existing = {row.module_name: int(row.enabled or 0) for row in (doc.module_access or []) if row.module_name}
	ordered_names = [m["module_name"] for m in allowed]
	current_names = [row.module_name for row in (doc.module_access or [])]

	if current_names == ordered_names:
		meta_by_name = {m["module_name"]: m for m in allowed}
		for row in doc.module_access:
			meta = meta_by_name.get(row.module_name)
			if meta:
				row.app_name = meta["app_name"]
				row.is_custom_module = meta["is_custom_module"]
		return

	doc.set("module_access", [])
	for m in allowed:
		doc.append(
			"module_access",
			{
				"enabled": existing.get(m["module_name"], 0),
				"module_name": m["module_name"],
				"app_name": m["app_name"],
				"is_custom_module": m["is_custom_module"],
			},
		)


def _resolve_core_user_id(employee_doc) -> str | None:
	ws_user = getattr(employee_doc, "workspace_user", None)
	if not ws_user:
		return None
	if frappe.db.exists("User", ws_user):
		return ws_user
	user_dt = f"{employee_doc.doctype.split(' ', 1)[0]} User"
	core_id = frappe.db.get_value(user_dt, ws_user, "frappe_user_id") if frappe.db.exists("DocType", user_dt) else None
	if core_id and frappe.db.exists("User", core_id):
		return core_id
	return frappe.db.get_value("User", {"email": ws_user}, "name")


def sync_user_module_access(doc, scope: str, base_roles: list[str]) -> None:
	"""Push checked module access + minimal app role to the linked Frappe User."""
	core_user_id = _resolve_core_user_id(doc)
	if not core_user_id or core_user_id in ("Administrator", "Guest"):
		return

	core_user = frappe.get_doc("User", core_user_id)
	checked = {row.module_name for row in (doc.module_access or []) if row.enabled}
	scoped_all = {m["module_name"] for m in get_allowed_modules_for_scope(scope)}

	if doc.status == "Active" and checked:
		existing_roles = {r.role for r in core_user.roles}
		for role in base_roles:
			if role not in existing_roles and frappe.db.exists("Role", role):
				core_user.append("roles", {"role": role})
	elif doc.status != "Active":
		core_user.set("roles", [])

	# Build block_modules strictly from unchecked modules inside this scope
	current_blocked = {b.module for b in (core_user.block_modules or [])}
	# Remove previously blocked modules that are now checked
	new_blocked = (current_blocked - checked) | (scoped_all - checked)

	# For Accounting (ERPNext custom scope), also block non-custom ERPNext modules
	if scope == "erpnext_custom":
		erp_all = set(frappe.get_all("Module Def", filters={"app_name": "erpnext"}, pluck="name"))
		new_blocked |= erp_all - checked

	core_user.set("block_modules", [{"module": m} for m in sorted(new_blocked)])
	core_user.flags.ignore_permissions = True
	core_user.save()


def check_app_permission() -> bool:
	"""Hide the Frappe HR icon when all HRMS modules are blocked for the current user."""
	from hrms.hr.utils import check_app_permission as base_check_app_permission

	if not base_check_app_permission():
		return False

	if frappe.session.user == "Administrator":
		return True

	from frappe.boot import get_app_modules

	return bool(get_app_modules("hrms"))
