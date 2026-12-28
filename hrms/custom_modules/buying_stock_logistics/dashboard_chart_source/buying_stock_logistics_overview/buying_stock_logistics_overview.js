frappe.provide("frappe.dashboards.chart_sources");

frappe.dashboards.chart_sources["Buying Stock Logistics Overview"] = {
	method: "hrms.custom_modules.buying_stock_logistics.dashboard_chart_source.buying_stock_logistics_overview.buying_stock_logistics_overview.get",
	filters: [],
};
