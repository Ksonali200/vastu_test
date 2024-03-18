// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Vastu Settings', {
	// refresh: function(frm) {

	// }
	add_tree_view_to_designation :function(frm) {

		frappe.call({
			method: "vastu.vastu.doctype.vastu_settings.vastu_settings.make_workorder_connection_link",
			callback: function(r) {
				frappe.msgprint("Tree View Added")
			}
		});
	},

	employee_confirmation_monthly_reminder:function(frm){

		frappe.call({
			method: "vastu.vastu.scheduler.employee_confirmation_monthly_reminder",
			callback: function(r) {
				frappe.msgprint("Tree View Added")
			}
		});

	}
});
