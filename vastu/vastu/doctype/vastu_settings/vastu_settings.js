// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Vastu Settings', {
	// refresh: function(frm) {

	// }
	add_tree_view_to_designation :function(frm) {

		frappe.call({
			method: "vastu.vastu.doctype.vastu_settings.vastu_settings.add_tree_view_to_designation",
			callback: function(r) {
				frappe.msgprint("Tree View Added")
			}
		});
	}
});
