import frappe
from frappe.model.document import Document


class BSRole(Document):
	def on_update(self):
		self._sync_user_role_counts()

	def on_trash(self):
		self._sync_user_role_counts(exclude_self=True)

	def _sync_user_role_counts(self, exclude_self: bool = False):
		affected = {row.workspace_user for row in (self.users or []) if row.workspace_user}
		prev = self.get_doc_before_save()
		if prev:
			affected.update(row.workspace_user for row in (prev.users or []) if row.workspace_user)

		for user_name in affected:
			if not frappe.db.exists("BS User", user_name):
				continue
			filters = {"parenttype": "BS Role", "workspace_user": user_name}
			if exclude_self:
				filters["parent"] = ("!=", self.name)
			count = frappe.db.count("BS Role User", filters)
			frappe.db.set_value("BS User", user_name, "assigned_roles_count", count, update_modified=False)
