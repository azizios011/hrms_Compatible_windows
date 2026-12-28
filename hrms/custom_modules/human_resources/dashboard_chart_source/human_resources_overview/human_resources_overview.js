frappe.provide("frappe.dashboards.chart_sources");

frappe.dashboards.chart_sources["Human Resources Overview"] = {
	method: "hrms.custom_modules.human_resources.dashboard_chart_source.human_resources_overview.human_resources_overview.get",
	filters: [],
};
