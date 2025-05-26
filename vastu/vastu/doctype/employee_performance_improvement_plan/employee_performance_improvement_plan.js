// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Employee Performance Improvement Plan', {
	refresh: function(frm) {

        if (
            !frm.is_new() &&
            (frappe.user_roles.includes("HR Manager") || frappe.user_roles.includes("System Manager"))
        ) {
            frm.add_custom_button('Reassign', () => {
                show_employee_assign_dialog(frm);
            });
        }

		if (frm.doc.pip_state == "PIP 2")
		{

			frm.add_custom_button(__('Employee Termination'), () => {
				frappe.model.open_mapped_doc({
					method: "vastu.vastu.doctype.employee_performance_improvement_plan.employee_performance_improvement_plan.create_employee_termination",
					frm: cur_frm
				})
			});
		}

		const today = frappe.datetime.get_today();
		const pip_end_date = frappe.datetime.add_days(frm.doc.pip_end_date, 0);

		if (frm.doc.pip_state === "PIP 2" && today > pip_end_date) {
			console.log("sssssssdddddddddd")
			frm.add_custom_button(__('Send PIP 2'), function() {
				frappe.call({
					method: "vastu.vastu.doctype.employee_performance_improvement_plan.employee_performance_improvement_plan.send_pip_2", 
					args: {
						doc: frm.doc.name,
						print_format: "Performance Improvement Plan"
					},
					callback: function (response) {
						if (response.message) {
							frappe.msgprint("PIP 2 Email Sent Successfully.");
							//window.open(response.message);
						}
					}
				});
			});
}


	},
	pip_start_date :function(frm){
		if(frm.doc.pip_1_duration == '7 Days'){
			frm.set_value('pip_end_date', frappe.datetime.add_days(frm.doc.pip_start_date, 7));
		}
		if(frm.doc.pip_1_duration == '15 Days'){
			frm.set_value('pip_end_date', frappe.datetime.add_days(frm.doc.pip_start_date, 15));
		}
		if(frm.doc.pip_1_duration == '30 Days'){
			frm.set_value('pip_end_date', frappe.datetime.add_days(frm.doc.pip_start_date, 30));
		}

		if(frm.doc.pip_2_duration == '15 Days'){
			frm.set_value('pip_end_date', frappe.datetime.add_days(frm.doc.pip_start_date, 15));
		}
		if(frm.doc.pip_2_duration == '30 Days'){
			frm.set_value('pip_end_date', frappe.datetime.add_days(frm.doc.pip_start_date, 30));
		}
	},

	pip_1_duration :function(frm){
		if(frm.doc.pip_1_duration == '7 Days'){
			frm.set_value('pip_end_date', frappe.datetime.add_days(frm.doc.pip_start_date, 7));
		}
		if(frm.doc.pip_1_duration == '15 Days'){
			frm.set_value('pip_end_date', frappe.datetime.add_days(frm.doc.pip_start_date, 15));
		}
		if(frm.doc.pip_1_duration == '30 Days'){
			frm.set_value('pip_end_date', frappe.datetime.add_days(frm.doc.pip_start_date, 30));
		}
	},

	pip_2_duration :function(frm){
		if(frm.doc.pip_2_duration == '15 Days'){
			frm.set_value('pip_end_date', frappe.datetime.add_days(frm.doc.pip_start_date, 15));
		}
		if(frm.doc.pip_2_duration == '30 Days'){
			frm.set_value('pip_end_date', frappe.datetime.add_days(frm.doc.pip_start_date, 30));
		}
	},

	pip_state: function(frm) {
		frm.clear_custom_buttons();
		console.log("halllooo 11111")
		const today = frappe.datetime.get_today();

		const pip_end_date = frappe.datetime.add_days(frm.doc.pip_end_date, 0);

		if (frm.doc.pip_state === "PIP 2" && today > pip_end_date) {
			frm.add_custom_button(__('Send PIP 2'), function() {
				frappe.call({
					method: "vastu.vastu.doctype.employee_performance_improvement_plan.employee_performance_improvement_plan.send_pip_2", 
					args: {
						doc: frm.doc.name,
						print_format: "Performance Improvement Plan"
					},
					callback: function (response) {
						frappe.msgprint("PIP 2 Email Sent Successfully.");
						if (response.message) {
							//window.open(response.message);
						}
					}
				});
			});
		}
	},	


	pip_end_date: function(frm) {
        frm.clear_custom_buttons();
		console.log("halllooo 222222")

        const today = frappe.datetime.get_today();
        const pip_end_date = frm.doc.pip_end_date;

        if (!pip_end_date) return;

        
        if (frm.doc.pip_state === "PIP 2" && today > pip_end_date) {
            frm.add_custom_button(__('Send PIP 2'), function() {
                frappe.call({
                    method: "vastu.vastu.doctype.employee_performance_improvement_plan.employee_performance_improvement_plan.send_pip_2", 
                    args: {
                        doc: frm.doc,
                        print_format: "Performance Improvement Plan"
                    },
                    callback: function (response) {
						
                        if (response.message) {
							frappe.msgprint("PIP 2 Email Sent Successfully.");
                            //window.open(response.message);
                        }
                    }
                });
            });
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



// frappe.ui.form.on('Employee Performance Improvement Plan', {
//     refresh(frm) {
//         if (
//             !frm.is_new() &&
//             (frappe.user_roles.includes("HR Manager") || frappe.user_roles.includes("System Manager"))
//         ) {
//             frm.add_custom_button('Reassign', () => {
//                 show_employee_assign_dialog(frm);
//             });
//         }
//     }
// });

function show_employee_assign_dialog(frm) {
    let dialog = new frappe.ui.Dialog({
        title: 'Assign Managers',
        fields: [
            {
                fieldname: 'l1_check',
                label: 'L1 Manager',
                fieldtype: 'Check',
                change: function () {
                    if (dialog.get_value('l1_check')) {
                        get_users_with_role('L1 Manager', function(users, user_map) {
                            dialog.set_df_property('l1_manager_select', 'options', [''].concat(users));
                            dialog.fields_dict['l1_manager_select'].refresh();
                            dialog.l1_map = user_map;
                        });
                    }
                }
            },
            {
                fieldname: 'l1_manager_select',
                label: 'Select L1 Manager',
                fieldtype: 'Select',
                depends_on: 'eval:doc.l1_check',
                options: []
            },
            {
                fieldname: 'l2_check',
                label: 'L2 Manager',
                fieldtype: 'Check',
                change: function () {
                    if (dialog.get_value('l2_check')) {
                        get_users_with_role('L2 Manager', function(users, user_map) {
                            dialog.set_df_property('l2_manager_select', 'options', [''].concat(users));
                            dialog.fields_dict['l2_manager_select'].refresh();
                            dialog.l2_map = user_map;
                        });
                    }
                }
            },
            {
                fieldname: 'l2_manager_select',
                label: 'Select L2 Manager',
                fieldtype: 'Select',
                depends_on: 'eval:doc.l2_check',
                options: []
            },
            {
                fieldname: 'hr_check',
                label: 'HR Manager',
                fieldtype: 'Check',
                change: function () {
                    if (dialog.get_value('hr_check')) {
                        get_users_with_role('HR Manager', function(users, user_map) {
                            dialog.set_df_property('hr_manager_select', 'options', [''].concat(users));
                            dialog.fields_dict['hr_manager_select'].refresh();
                            dialog.hr_map = user_map;
                        });
                    }
                }
            },
            {
                fieldname: 'hr_manager_select',
                label: 'Select HR Manager',
                fieldtype: 'Select',
                depends_on: 'eval:doc.hr_check',
                options: []
            },
        ],
        primary_action_label: 'Assign',
        primary_action(values) {
            if (values.l1_check && values.l1_manager_select) {
                frm.set_value('l1_manager', values.l1_manager_select);
                frm.set_value('l1_manager_name', dialog.l1_map?.[values.l1_manager_select] || '');
            }
            if (values.l2_check && values.l2_manager_select) {
                frm.set_value('l2_manager', values.l2_manager_select);
                frm.set_value('l2_manager_name', dialog.l2_map?.[values.l2_manager_select] || '');
            }
            if (values.hr_check && values.hr_manager_select) {
                frm.set_value('hr_manager', values.hr_manager_select);
                frm.set_value('hr_manager_name', dialog.hr_map?.[values.hr_manager_select] || '');
            }
            frm.save();
            dialog.hide();
        }
    });

    dialog.show();
}

function get_users_with_role(role, callback) {
    frappe.call({
        method: "vastu.api.get_users_by_role",
        args: {
            role: role
        },
        callback: function (r) {
            if (r.message) {
                const user_options = r.message;
                const user_map = {};
                user_options.forEach(user => {
                    const full_name = user.label.split(' (')[0];
                    user_map[user.value] = full_name;
                });
                callback(user_options, user_map);
            }
        }
    });
}