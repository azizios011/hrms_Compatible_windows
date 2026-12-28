frappe.provide("frappe.dashboards.chart_sources");

frappe.dashboards.chart_sources["System Framework Overview"] = {
	method: "hrms.custom_modules.system_framework.dashboard_chart_source.system_framework_overview.system_framework_overview.get",
	filters: [],
};
