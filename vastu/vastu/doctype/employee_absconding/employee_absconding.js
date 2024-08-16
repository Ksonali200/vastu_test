// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Employee Absconding', {
	refresh: function(frm) {
		if (frm.doc.workflow_state == "sent 2nd Warning"){

			frm.add_custom_button(__('Employee Termination'), () => {
				frappe.model.open_mapped_doc({
					method: "vastu.api.create_employee_terminations",
					frm: cur_frm
				})
			});
		}	
	},
});

cur_frm.fields_dict["employee"].get_query = function (doc) {
	return {
		filters: {
			status: ["not in", ["Left","Inactive","Suspended"]],'company_email':["!=", frappe.session.user]
		},
	};
};