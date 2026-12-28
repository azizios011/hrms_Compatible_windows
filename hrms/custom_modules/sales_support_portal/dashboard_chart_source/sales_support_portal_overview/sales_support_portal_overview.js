frappe.provide("frappe.dashboards.chart_sources");

frappe.dashboards.chart_sources["Sales Support Portal Overview"] = {
	method: "hrms.custom_modules.sales_support_portal.dashboard_chart_source.sales_support_portal_overview.sales_support_portal_overview.get",
	filters: [],
};
