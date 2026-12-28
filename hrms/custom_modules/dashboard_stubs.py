import frappe


@frappe.whitelist()
def get_temp_number_card(filters: str | list | dict | None = None) -> dict:
	"""Placeholder KPI stub for custom role-section workspaces (no DocType link)."""
	return {"value": 0, "fieldtype": "Int"}


@frappe.whitelist()
def get_temp_chart_data(
	chart_name: str | None = None,
	chart: str | dict | None = None,
	no_cache: int | None = None,
	filters: str | list | dict | None = None,
	from_date: str | None = None,
	to_date: str | None = None,
	timespan: str | None = None,
	time_interval: str | None = None,
	heatmap_year: str | int | None = None,
) -> dict:
	"""Placeholder chart stub returning empty series ('No data yet')."""
	return {
		"labels": [],
		"datasets": [{"name": "Temp", "values": []}],
	}
