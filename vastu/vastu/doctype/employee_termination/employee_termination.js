// frappe.ui.form.on('Employee Termination', {
// 	refresh: function(frm) {
// 		{
// 			if (frappe.user.has_role('Employee')){	
// 				$(".form-assignments").hide();
// 				$(".form-attachments").hide();
// 				$(".form-shared").hide();
// 				$(".form-tags").hide();
// 				$(".form-sidebar-stats").hide();
// 				$(".list-unstyled.sidebar-menu.text-muted").hide();
// 			}
// 		}
		
// 	},
// });	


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


// cur_frm.add_fetch("employee","scheduled_confirmation_date","offer_date");
// cur_frm.add_fetch("employee", "permanent_address", "permanent_address");
// cur_frm.add_fetch("employee", "cell_number", "cell_number");
cur_frm.add_fetch("employee", "company_email", "company_email");
cur_frm.add_fetch("employee", "personal_email", "personal_email");
cur_frm.add_fetch("termination_terms", "terms", "terms");

cur_frm.fields_dict["employee"].get_query = function (doc){
	return {
		filters: {
			status: ["not in", ["Left","Inactive","Suspended"]],'company_email':["!=", frappe.session.user]
		},
	};
};