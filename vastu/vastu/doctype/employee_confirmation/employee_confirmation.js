// frappe.ui.form.on('Employee Confirmation', {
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

frappe.ui.form.on('Employee Confirmation', {
	refresh: function(frm){
        if (
            !frm.is_new() &&
            (frappe.user_roles.includes("HR Manager") || frappe.user_roles.includes("System Manager"))
        ) {
            frm.add_custom_button('Reassign', () => {
                show_employee_assign_dialog(frm);
            });
        }

		if(frm.doc.l1_manager == frappe.session.user){
			frm.set_df_property('final_confirmation_date','read_only',1);
		}
	}
});

frappe.ui.form.on('Employee Confirmation', {

	confirmation_status: function (frm) {
		// if (frm.doc.confirmation_status ==="Confirmed"){
			frm.set_df_property('key_achievement', 'reqd', 1);
			frm.set_df_property('functional_knowledge', 'reqd', 1);
			frm.set_df_property('discipline', 'reqd', 1);
			frm.set_df_property('externally_focused_customer_centric', 'reqd', 1);
			frm.set_df_property('execution_excellence', 'reqd', 1);
			frm.set_df_property('ethical_transparent', 'reqd', 1);
			frm.set_df_property('engaging_inclusive', 'reqd', 1);
			
		// }
		// else{
		// 	frm.set_df_property('key_achievement', 'reqd', 0);
		// 	frm.set_df_property('functional_knowledge', 'reqd', 0);
		// 	frm.set_df_property('discipline', 'reqd', 0);
		// 	frm.set_df_property('externally_focused_customer_centric', 'reqd', 0);
		// 	frm.set_df_property('execution_excellence', 'reqd', 0);
		// 	frm.set_df_property('ethical_transparent', 'reqd', 0);
		// 	frm.set_df_property('engaging_inclusive', 'reqd',0);
		// }
	},

	refresh:function(frm){
		if (frm.doc.workflow_state =="Draft" || frm.doc.workflow_state == "Rejected by L2"){
			frm.set_df_property('l1_additional_feedback', 'reqd', 1);
			frm.set_df_property('l2_additional_feedback', 'reqd', 0);
			frm.set_df_property('l2_additional_feedback', 'read_only', 1);
		}
		if (frm.doc.workflow_state =="Pending With L2" || frm.doc.workflow_state =="Rejected by HR"){
			frm.set_df_property('l2_additional_feedback', 'reqd', 1);
			frm.set_df_property('l2_additional_feedback', 'read_only', 0);
			frm.set_df_property('l1_additional_feedback', 'reqd', 0);
			frm.set_df_property('l1_additional_feedback', 'read_only', 1);
		}
		if (frm.doc.workflow_state =="Pending With HR"){
			frm.set_df_property('l2_additional_feedback', 'reqd', 0);
			frm.set_df_property('l1_additional_feedback', 'reqd', 0);
			frm.set_df_property('l1_additional_feedback', 'read_only', 1);
			frm.set_df_property('l2_additional_feedback', 'read_only', 1);
		}
	}

});


cur_frm.fields_dict["employee"].get_query = function (doc) {
	return {
		filters: {
			status: ["not in", ["Left","Inactive","Suspended"]],
			confirmation_status : ["not in", ["Confirmed"]]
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



frappe.ui.form.on('Employee Confirmation', {
    onload(frm) {
        const allowed_roles = ['HR Manager', 'System Manager'];
        const has_permission = allowed_roles.some(role => frappe.user.has_role(role));

        if (!has_permission) {
            function disableSidebar() {
                // Hide sidebar & toggle
                frm.page.sidebar.hide();
                frm.page.wrapper.find('.sidebar-toggle').hide();

                // Remove content inside sidebar (extra safety)
                frm.page.sidebar.empty();

                // Block show/toggle permanently
                frm.page.sidebar.show = function () {};
                frm.page.sidebar.toggle = function () {};
            }

            // Initial call
            disableSidebar();

            // Reapply when form is refreshed
            frm.refresh = (function(original_refresh) {
                return function() {
                    original_refresh.apply(this, arguments);
                    disableSidebar();
                };
            })(frm.refresh);

            // Watch for DOM changes and hide sidebar again if shown
            const observer = new MutationObserver(() => {
                if (frm.page.sidebar.is(':visible')) {
                    disableSidebar();
                }
            });

            observer.observe(frm.page.wrapper[0], {
                childList: true,
                subtree: true,
            });
        }
    }
});
