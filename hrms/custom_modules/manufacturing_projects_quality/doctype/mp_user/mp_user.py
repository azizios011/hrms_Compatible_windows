import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime, random_string


class MPUser(Document):
	def validate(self):
		if not self.created_on:
			self.created_on = now_datetime()
		if not self.full_name:
			parts = [p for p in (self.first_name, self.last_name) if p]
			self.full_name = " ".join(parts) or self.email
		if not self.first_name and self.full_name:
			split_name = self.full_name.strip().split(" ", 1)
			self.first_name = split_name[0]
			if len(split_name) > 1 and not self.last_name:
				self.last_name = split_name[1]

	def after_insert(self):
		# Users created through the portal already have their Frappe account created.
		if getattr(self.flags, "from_portal_signup", False):
			if self.email and not self.frappe_user_id:
				self.db_set("frappe_user_id", self.email, update_modified=False)
			return

		if not self.email or frappe.db.exists("User", self.email):
			if self.email and not self.frappe_user_id:
				self.db_set("frappe_user_id", self.email, update_modified=False)
			return

		password = self.get_password("new_password", raise_exception=False) or random_string(12)
		core_user = frappe.get_doc(
			{
				"doctype": "User",
				"email": self.email,
				"first_name": self.first_name or self.full_name,
				"last_name": self.last_name or "",
				"enabled": 1 if self.status == "Active" else 0,
				"user_type": "Website User",
				"new_password": password,
				"send_welcome_email": 0,
			}
		)
		core_user.flags.ignore_permissions = True
		core_user.flags.ignore_password_policy = True
		core_user.flags.no_welcome_mail = True
		core_user.insert()

		# Keep workspace-created users role-less even if other apps attach a role on User.after_insert.
		core_user.reload()
		if core_user.roles or core_user.user_type != "Website User":
			core_user.set("roles", [])
			core_user.user_type = "Website User"
			core_user.flags.ignore_permissions = True
			core_user.save()

		self.db_set("frappe_user_id", core_user.name, update_modified=False)
		if self.new_password:
			self.db_set("new_password", "", update_modified=False)
