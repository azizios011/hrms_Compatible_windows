import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime


class SFUser(Document):
	def validate(self):
		if self.email:
			self.email = self.email.strip().lower()
		if not self.created_on:
			self.created_on = now_datetime()
		if not self.full_name:
			parts = [p for p in (self.first_name, self.last_name) if p]
			self.full_name = " ".join(parts) or (self.email.split("@", 1)[0] if self.email else "")
		if not self.first_name and self.full_name:
			split_name = self.full_name.strip().split(" ", 1)
			self.first_name = split_name[0]
			if len(split_name) > 1 and not self.last_name:
				self.last_name = split_name[1]

	def after_insert(self):
		# Portal signup or system-user sync already handles/links the core User record.
		if getattr(self.flags, "from_portal_signup", False):
			if self.email and not self.frappe_user_id:
				core_id = frappe.db.get_value("User", {"email": self.email}, "name")
				if core_id:
					self.db_set("frappe_user_id", core_id, update_modified=False)
			return

		if not self.email:
			return

		existing_id = frappe.db.get_value("User", {"email": self.email}, "name")
		if existing_id:
			if not self.frappe_user_id:
				self.db_set("frappe_user_id", existing_id, update_modified=False)
			return

		# Pre-register role-less Website User with NO password; the user sets their
		# own password later through their workspace portal Sign Up page.
		core_user = frappe.get_doc(
			{
				"doctype": "User",
				"email": self.email,
				"first_name": self.first_name or self.full_name,
				"last_name": self.last_name or "",
				"enabled": 1 if self.status == "Active" else 0,
				"user_type": "Website User",
				"send_welcome_email": 0,
			}
		)
		core_user.flags.ignore_permissions = True
		core_user.flags.no_welcome_mail = True
		core_user.insert()

		# Strip any role attached by other apps (e.g. Drive User) so pre-registered users have 0 roles.
		core_user.reload()
		if core_user.roles or core_user.user_type != "Website User":
			core_user.set("roles", [])
			core_user.user_type = "Website User"
			core_user.flags.ignore_permissions = True
			core_user.save()

		self.db_set("frappe_user_id", core_user.name, update_modified=False)
