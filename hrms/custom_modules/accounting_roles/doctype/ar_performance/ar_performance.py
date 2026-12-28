from frappe.model.document import Document
from frappe.utils import getdate, nowdate


class ARPerformance(Document):
	def validate(self):
		if not self.period_year:
			self.period_year = getdate(nowdate()).year
		logs = self.activities or []
		self.total_changes = len(logs)
		self.active_days = len({str(row.activity_date) for row in logs if row.activity_date})
