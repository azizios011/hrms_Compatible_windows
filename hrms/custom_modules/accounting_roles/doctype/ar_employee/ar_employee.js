frappe.ui.form.on("AR Employee", {
	refresh(frm) {
		if (frm.is_new() && !(frm.doc.module_access || []).length) {
			load_ar_modules(frm);
		}
		frm.add_custom_button(__("Reload Modules"), () => load_ar_modules(frm), __("Modules"));
		frm.add_custom_button(__("Check All"), () => set_ar_all_modules(frm, 1), __("Modules"));
		frm.add_custom_button(__("Uncheck All"), () => set_ar_all_modules(frm, 0), __("Modules"));
	},
});

function load_ar_modules(frm) {
	frappe.call({
		method: "hrms.custom_modules.module_access.fetch_scope_modules",
		args: { scope: "erpnext_custom" },
		callback(r) {
			const rows = r.message || [];
			const existing = {};
			(frm.doc.module_access || []).forEach((d) => {
				if (d.module_name) existing[d.module_name] = cint(d.enabled);
			});
			frm.clear_table("module_access");
			rows.forEach((m) => {
				const child = frm.add_child("module_access");
				child.enabled = existing[m.module_name] || 0;
				child.module_name = m.module_name;
				child.app_name = m.app_name;
				child.is_custom_module = m.is_custom_module;
			});
			frm.refresh_field("module_access");
			if (!frm.is_new()) frm.dirty();
		},
	});
}

function set_ar_all_modules(frm, value) {
	(frm.doc.module_access || []).forEach((d) => {
		d.enabled = value;
	});
	frm.refresh_field("module_access");
	frm.dirty();
}
