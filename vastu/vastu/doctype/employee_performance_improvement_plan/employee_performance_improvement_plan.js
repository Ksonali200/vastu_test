// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Employee Performance Improvement Plan', {
	refresh: function(frm) {


		if (frm.doc.pip_state == "PIP 2")
		{

			frm.add_custom_button(__('Employee Termination'), () => {
				frappe.model.open_mapped_doc({
					method: "vastu.vastu.doctype.employee_performance_improvement_plan.employee_performance_improvement_plan.create_employee_termination",
					frm: cur_frm
				})
			});
		}
		

	},
	pip_start_date :function(frm){
		if(frm.doc.pip_start_date){
			frm.set_value('pip_end_date', frappe.datetime.add_days(frm.doc.pip_start_date, 44));
		}

	},
	before_workflow_action :function (frm,action) {
		// Reject
		
		if (frm.selected_workflow_action ==='Close') {
			openClosedReasonPrompt(frm,frm.selected_workflow_action)
        }

		function openClosedReasonPrompt(frm, action) {
			frappe.prompt({
				fieldname: 'reason_for_close',
				label: __('Reason for Close'),
				fieldtype: 'Small Text',
				reqd: true,
				}, (values) => {
				   	if (values.reason_for_close){
						
						frappe.call({
							method: "vastu.vastu.doctype.employee_performance_improvement_plan.employee_performance_improvement_plan.add_reason",
							args: {
								name:frm.doc.name,
								employee: frm.doc.employee,
								action: action,
								reason:values.reason_for_close
							},
							callback: function(r) {
								if(!r.exc) {
									console.log("Comment Added")
									location.reload();
								}
							}
						});
					}
				}, __('Enter Reason for Close'), __('Submit'));
		}


		if (frm.selected_workflow_action ==='Cancel') {
			openCancelReasonPrompt(frm,frm.selected_workflow_action)
        }

		function openCancelReasonPrompt(frm, action) {
			frappe.prompt({
				fieldname: 'reason_for_cancel',
				label: __('Reason for Cancel'),
				fieldtype: 'Small Text',
				reqd: true,
				}, (values) => {
				   	if (values.reason_for_cancel){
						
						frappe.call({
							method: "vastu.vastu.doctype.employee_performance_improvement_plan.employee_performance_improvement_plan.add_reason",
							args: {
								name:frm.doc.name,
								employee: frm.doc.employee,
								action: action,
								reason:values.reason_for_cancel
							},
							callback: function(r) {
								if(!r.exc) {
									console.log("Comment Added")
									location.reload();
								}
							}
						});
					}
				}, __('Enter Reason for Cancel'), __('Submit'));
		}

	},
});


cur_frm.fields_dict["employee"].get_query = function (doc) {
	return {
		filters: {
			status: ["not in", ["Left","Inactive","Suspended"]],
		},
	};
};