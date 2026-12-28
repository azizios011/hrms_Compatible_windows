frappe.ui.form.on("DR Performance", {
	refresh(frm) {
		render_dr_heatmap(frm);
	},
	period_year(frm) {
		render_dr_heatmap(frm);
	},
});

frappe.ui.form.on("DR Activity Log", {
	activities_add(frm) {
		render_dr_heatmap(frm);
	},
	activities_remove(frm) {
		render_dr_heatmap(frm);
	},
	activity_date(frm) {
		render_dr_heatmap(frm);
	},
});

function render_dr_heatmap(frm) {
	const field = frm.get_field("activity_heatmap");
	const detail_field = frm.get_field("day_details");
	if (!field || !field.$wrapper) return;

	const year = cint(frm.doc.period_year) || new Date().getFullYear();
	const by_date = {};
	(frm.doc.activities || []).forEach((row) => {
		if (!row.activity_date) return;
		const key = String(row.activity_date).slice(0, 10);
		if (!by_date[key]) by_date[key] = [];
		by_date[key].push(row);
	});

	const start = new Date(Date.UTC(year, 0, 1));
	const end = new Date(Date.UTC(year, 11, 31));
	const grid_start = new Date(start);
	grid_start.setUTCDate(start.getUTCDate() - start.getUTCDay());

	const weeks = [];
	let cursor = new Date(grid_start);
	while (cursor <= end || cursor.getUTCDay() !== 0) {
		const week = [];
		for (let d = 0; d < 7; d++) {
			const iso = cursor.toISOString().slice(0, 10);
			const in_year = cursor.getUTCFullYear() === year;
			const count = in_year && by_date[iso] ? by_date[iso].length : 0;
			week.push({ iso, in_year, count, month: cursor.getUTCMonth(), day: cursor.getUTCDate() });
			cursor.setUTCDate(cursor.getUTCDate() + 1);
		}
		weeks.push(week);
		if (weeks.length > 54) break;
	}

	const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
	const colors = ["var(--control-bg)", "#0e4429", "#006d32", "#26a641", "#39d353"];
	const level = (c) => (c === 0 ? 0 : c === 1 ? 1 : c <= 3 ? 2 : c <= 5 ? 3 : 4);

	const month_labels = weeks.map((w, idx) => {
		const first_in_year = w.find((cell) => cell.in_year && cell.day <= 7);
		if (first_in_year && (idx === 0 || !weeks[idx - 1].some((c) => c.in_year && c.month === first_in_year.month))) {
			return `<span style="width:14px;font-size:10px;color:var(--text-muted);display:inline-block;overflow:visible;white-space:nowrap;">${months[first_in_year.month]}</span>`;
		}
		return `<span style="width:14px;display:inline-block;"></span>`;
	}).join("");

	const cols_html = weeks.map((w) => {
		const cells = w.map((c) => {
			if (!c.in_year) return `<div style="width:11px;height:11px;margin:1.5px 0;"></div>`;
			const bg = colors[level(c.count)];
			const title = `${c.iso}: ${c.count} change${c.count === 1 ? "" : "s"}`;
			return `<div class="gh-day-cell" data-date="${c.iso}" title="${frappe.utils.escape_html(title)}" style="width:11px;height:11px;margin:1.5px 0;border-radius:2px;background:${bg};border:1px solid var(--border-color);cursor:pointer;"></div>`;
		}).join("");
		return `<div style="display:flex;flex-direction:column;margin-right:3px;">${cells}</div>`;
	}).join("");

	const total_year = Object.keys(by_date).filter((k) => k.startsWith(`${year}-`)).reduce((acc, k) => acc + by_date[k].length, 0);

	field.$wrapper.html(`
		<div style="border:1px solid var(--border-color);border-radius:8px;padding:12px 14px;overflow-x:auto;">
			<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
				<div style="font-size:12px;color:var(--text-color);font-weight:600;">
					${total_year} change${total_year === 1 ? "" : "s"} in ${year}
				</div>
				<div style="display:flex;align-items:center;gap:4px;font-size:11px;color:var(--text-muted);">
					<span>Less</span>
					${colors.map((c) => `<span style="width:10px;height:10px;border-radius:2px;background:${c};border:1px solid var(--border-color);display:inline-block;"></span>`).join("")}
					<span>More</span>
				</div>
			</div>
			<div style="display:flex;margin-left:28px;margin-bottom:4px;">${month_labels}</div>
			<div style="display:flex;align-items:flex-start;">
				<div style="display:flex;flex-direction:column;width:24px;margin-right:4px;font-size:10px;color:var(--text-muted);line-height:14px;">
					<span>&nbsp;</span><span>Mon</span><span>&nbsp;</span><span>Wed</span><span>&nbsp;</span><span>Fri</span><span>&nbsp;</span>
				</div>
				<div style="display:flex;">${cols_html}</div>
			</div>
		</div>
	`);

	const show_day = (iso) => {
		if (!detail_field || !detail_field.$wrapper) return;
		const rows = by_date[iso] || [];
		if (!rows.length) {
			detail_field.$wrapper.html(`<div style="font-size:12px;color:var(--text-muted);padding:8px 2px;">No changes recorded on <b>${frappe.utils.escape_html(iso)}</b>.</div>`);
			return;
		}
		const items = rows.map((r) => `
			<li style="margin:4px 0;font-size:12px;">
				<span class="badge badge-info" style="margin-right:6px;">${frappe.utils.escape_html(r.change_type || "Update")}</span>
				<b>${frappe.utils.escape_html(r.place_name || "General")}</b>: ${frappe.utils.escape_html(r.change_summary || "")}
				${r.reference ? `<span style="color:var(--text-muted);">(${frappe.utils.escape_html(r.reference)})</span>` : ""}
			</li>
		`).join("");
		detail_field.$wrapper.html(`<div style="padding:8px 12px;border:1px solid var(--border-color);border-radius:6px;margin-top:6px;"><div style="font-size:12px;font-weight:600;margin-bottom:4px;">Changes on ${frappe.utils.escape_html(iso)}</div><ul style="padding-left:18px;margin:0;">${items}</ul></div>`);
	};

	field.$wrapper.find(".gh-day-cell").on("click", function () {
		show_day($(this).attr("data-date"));
	});

	if (detail_field && detail_field.$wrapper) {
		detail_field.$wrapper.html(`<div style="font-size:12px;color:var(--text-muted);padding:8px 2px;">Click any day on the graph above to see the changes made there.</div>`);
	}
}
