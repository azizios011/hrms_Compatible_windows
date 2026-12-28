frappe.provide("frappe.dashboards.chart_sources");

frappe.dashboards.chart_sources["Drive Roles Overview"] = {
	method: "hrms.custom_modules.drive_roles.dashboard_chart_source.drive_roles_overview.drive_roles_overview.get",
	filters: [],
};
