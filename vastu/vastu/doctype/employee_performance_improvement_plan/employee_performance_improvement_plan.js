// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Employee Performance Improvement Plan', {

    validate: function(frm) {
        
        if (frm.doc.pip_state === 'PIP 1' && frm.doc.pip_end_date) {
            frm.doc.pip_date = frm.doc.pip_end_date;
        }
         if (frm.doc.pip_end_date < frm.doc.pip_start_date)
        {
            frappe.throw("PIP Start Date can not be greater than PIP End Date")
        }
    },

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

        if (frm.doc.pip_state === "PIP 2" && frm.doc.pip_end_date) {
            //const today = frappe.datetime.str_to_obj(today_str);

            if (today > frm.doc.pip_date) {
                
                frm.add_custom_button(__('Send PIP 2'), function() {
                    frappe.call({
                        method: "vastu.vastu.doctype.employee_performance_improvement_plan.employee_performance_improvement_plan.send_pip_2",
                        args: {
                            doc: frm.doc.name,
                            print_format: "Performance Improvement Plan"
                        },
                        callback: function(response) {
                            if (response.message) {
                                frappe.msgprint("PIP 2 Email Sent Successfully.");
                            }
                        }
                    });
                });
            }
        }
    
    
		// const today = frappe.datetime.get_today();

        // if (frm.doc.pip_state === "PIP 2" && frm.doc.pip_end_date) {
        //     const pip_end_date = frappe.datetime.add_days(frm.doc.pip_end_date, 0);

        //     if (today > pip_end_date) {
        //         frm.add_custom_button(__('Send PIP 2'), function() {
        //             frappe.call({
        //                 method: "vastu.vastu.doctype.employee_performance_improvement_plan.employee_performance_improvement_plan.send_pip_2",
        //                 args: {
        //                     doc: frm.doc.name,
        //                     print_format: "Performance Improvement Plan"
        //                 },
        //                 callback: function(response) {
        //                     if (response.message) {
        //                         frappe.msgprint("PIP 2 Email Sent Successfully.");
        //                     }
        //                 }
        //             });
        //         });
        //     }
        // }
    

		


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
                        get_users_with_role('L1 Manager', function (users, user_map) {
                            dialog.l1_map = user_map;
                            dialog.l1_users = users.map(user => user.value);
                        });
                    }
                }
            },
            {
                fieldname: 'l1_manager_select',
                label: 'Select L1 Manager',
                fieldtype: 'Link',
                options: 'User',
                get_query: () => {
                    return {
                        filters: {
                            name: ['in', dialog.l1_users || []]
                        }
                    };
                },
                depends_on: 'eval:doc.l1_check'
            },
            {
                fieldname: 'l2_check',
                label: 'L2 Manager',
                fieldtype: 'Check',
                change: function () {
                    if (dialog.get_value('l2_check')) {
                        get_users_with_role('L2 Manager', function (users, user_map) {
                            dialog.l2_map = user_map;
                            dialog.l2_users = users.map(user => user.value);
                        });
                    }
                }
            },
            {
                fieldname: 'l2_manager_select',
                label: 'Select L2 Manager',
                fieldtype: 'Link',
                options: 'User',
                get_query: () => {
                    return {
                        filters: {
                            name: ['in', dialog.l2_users || []]
                        }
                    };
                },
                depends_on: 'eval:doc.l2_check'
            },
            {
                fieldname: 'hr_check',
                label: 'HR Manager',
                fieldtype: 'Check',
                change: function () {
                    if (dialog.get_value('hr_check')) {
                        get_users_with_role('HR Manager', function (users, user_map) {
                            dialog.hr_map = user_map;
                            dialog.hr_users = users.map(user => user.value);
                        });
                    }
                }
            },
            {
                fieldname: 'hr_manager_select',
                label: 'Select HR Manager',
                fieldtype: 'Link',
                options: 'User',
                get_query: () => {
                    return {
                        filters: {
                            name: ['in', dialog.hr_users || []]
                        }
                    };
                },
                depends_on: 'eval:doc.hr_check'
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