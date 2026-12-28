from frappe.model.document import Document

from hrms.custom_modules.module_access import populate_module_rows, sync_user_module_access

SCOPE = "books_custom"
BASE_ROLES = ['Books User']


class BREmployee(Document):
	def validate(self):
		populate_module_rows(self, SCOPE)

	def on_update(self):
		sync_user_module_access(self, SCOPE, BASE_ROLES)
