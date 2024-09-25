// frappe.ui.form.on('Employee Absconding', {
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
		if (frm.doc.workflow_state === 'Sent 2nd Warning') {
			alert("2222222222222")
			frappe.call({
				doc: frm.doc,
				method:'update_on_workflow_action',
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