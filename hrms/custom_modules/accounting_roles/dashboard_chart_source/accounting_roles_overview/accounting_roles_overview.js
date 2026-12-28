frappe.provide("frappe.dashboards.chart_sources");

frappe.dashboards.chart_sources["Accounting Roles Overview"] = {
	method: "hrms.custom_modules.accounting_roles.dashboard_chart_source.accounting_roles_overview.accounting_roles_overview.get",
	filters: [],
};
