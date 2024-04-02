// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Employee Termination', {
	refresh: function(frm) {

		if (frm.doc.docstatus == 1){
			frm.add_custom_button(__('Create Employee Separation'), () => {
				frappe.model.open_mapped_doc({
					method: "vastu.vastu.doctype.employee_termination.employee_termination.create_employee_separation",
					frm: cur_frm
				})
			});
		}

	}
});
