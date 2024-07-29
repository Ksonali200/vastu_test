// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Employee Absconding', {
	refresh: function(frm) {
		if (frm.doc.docstatus == 1){

			frm.add_custom_button(__('Employee Termination'), () => {
				frappe.model.open_mapped_doc({
					method: "vastu.api.create_employee_terminations",
					frm: cur_frm
				})
			});
		}

		
	},

	// absconding_date :function(frm){
	// 	if(frm.doc.absconding_date){
	// 		frm.set_value('reminder_for_pip_2', frappe.datetime.add_days(frm.doc.absconding_date, 1));
	// 	}

	// },
});

cur_frm.fields_dict["employee"].get_query = function (doc) 
	{
		return {
			filters: {
				status: ["not in", ["Left","Inactive","Suspended"]],'company_email':["!=", frappe.session.user]
			},
		};
	};