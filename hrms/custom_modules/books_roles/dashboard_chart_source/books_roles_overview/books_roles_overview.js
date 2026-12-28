frappe.provide("frappe.dashboards.chart_sources");

frappe.dashboards.chart_sources["Books Roles Overview"] = {
	method: "hrms.custom_modules.books_roles.dashboard_chart_source.books_roles_overview.books_roles_overview.get",
	filters: [],
};
