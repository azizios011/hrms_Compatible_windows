frappe.provide("frappe.dashboards.chart_sources");

frappe.dashboards.chart_sources["Manufacturing Projects Quality Overview"] = {
	method: "hrms.custom_modules.manufacturing_projects_quality.dashboard_chart_source.manufacturing_projects_quality_overview.manufacturing_projects_quality_overview.get",
	filters: [],
};
