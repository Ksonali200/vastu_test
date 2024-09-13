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
	before_workflow_action: function(frm){
		alert("11111111111111")
		alert("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",frm.doc.workflow_state)
		console.log("-----------------------------------------",frm.doc.workflow_state)
		if (frm.doc.workflow_state === 'Submitted') {
			alert("2222222222222")
			frappe.call({
				method:'vastu.vastu.doctype.employee_absconding.employee_absconding.update_on_workflow_action',
				args: {
					docname: frm.doc.name,
				},
				callback: function(response) {
					console.log("...........................",response)
				}
			});
		}
	}
});

cur_frm.fields_dict["employee"].get_query = function (doc) {
	return {
		filters: {
			status: ["not in", ["Left","Inactive","Suspended"]],'company_email':["!=", frappe.session.user]
		},
	};
};