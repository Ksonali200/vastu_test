frappe.ui.form.on("Leave Application", {
    refresh(frm){
        if (
            !frm.is_new() &&
            (frappe.user_roles.includes("HR Manager") || frappe.user_roles.includes("System Manager"))
        ) {
            frm.add_custom_button('Reassign', () => {
                show_employee_assign_dialog(frm);
            });
        }
		
		if (frappe.user.has_role('Employee')) {
			frm.set_df_property("from_date","read_only",0)
			frm.set_df_property("to_date","read_only",0)
		}
        else{
			frm.set_df_property("from_date","read_only",1)
			frm.set_df_property("to_date","read_only",1)
		}
    },
});


frappe.ui.form.on('Leave Application', 'leave_type' ,function(frm,  cdt, cdn){
	if(frm.doc.leave_type =='Floating Holiday' || frm.doc.leave_type =='Wellness Leave'){
		frm.set_df_property("status","read_only",1)
	}
	else{
		frm.set_df_property("status","read_only",0)
	}
	frappe.call({
        method: "vastu.vastu.custom_scripts.leave_application.leave_application.fetch_floating_leaves",
        args: {
            'leave_type': frm.doc.leave_type,
        },
		callback: function (r) {
			
			frm.doc.custom_floating_leaves = [];
			for (let i = 0; i < r.message.custom_floating_leaves.length; i++) {

			frm.add_child('custom_floating_leaves', {
				'floating_leaves': r.message.custom_floating_leaves[i].floating_leaves,
				'date': r.message.custom_floating_leaves[i].date,
			})}
			
			frm.refresh_field('custom_floating_leaves')

		}
	});

})



// frappe.ui.form.on('Leave Application', {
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
                frm.set_value('custom_l1_manager', values.l1_manager_select);
                frm.set_value('custom_l1_manager_name', dialog.l1_map?.[values.l1_manager_select] || '');
            }
            if (values.l2_check && values.l2_manager_select) {
                frm.set_value('custom_l2_manager', values.l2_manager_select);
                frm.set_value('custom_l2_manager_name', dialog.l2_map?.[values.l2_manager_select] || '');
            }
            if (values.hr_check && values.hr_manager_select) {
                frm.set_value('custom_hr_manager', values.hr_manager_select);
                frm.set_value('custom_hr_manager_name', dialog.hr_map?.[values.hr_manager_select] || '');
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

frappe.ui.form.on('Leave Application', {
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
