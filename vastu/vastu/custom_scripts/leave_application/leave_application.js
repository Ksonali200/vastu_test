// frappe.ui.form.on("Leave Application", {
//     refresh(frm){
//         if (
//             !frm.is_new() &&
//             (frappe.user_roles.includes("HR Manager") || frappe.user_roles.includes("System Manager"))
//         ) {
//             frm.add_custom_button('Reassign', () => {
//                 show_employee_assign_dialog(frm);
//             });
//         }
		
// 		if (frappe.user.has_role('Employee')) {
// 			frm.set_df_property("from_date","read_only",0)
// 			frm.set_df_property("to_date","read_only",0)
// 		}
//         else{
// 			frm.set_df_property("from_date","read_only",1)
// 			frm.set_df_property("to_date","read_only",1)
// 		}
//         if (frappe.session.user !== "Administrator") {
//             const fields_to_hide = [
//                 "section_break_7",
//                 "leave_approver",
//                 "custom_leave_approver_name1",
//                 "leave_approver_name",
//                 "custom_leave_approver",
//                 "custom_leave_approver_name",
//                 "follow_via_email"
//             ];
//             fields_to_hide.forEach(field => {
//                 frm.set_df_property(field, "hidden", 1);
//             });
//         }
//     },
// });

frappe.ui.form.on("Leave Application", {
    refresh(frm) {
        if (
            !frm.is_new() &&
            (frappe.user_roles.includes("HR Manager") || frappe.user_roles.includes("System Manager"))
        ) {
            frm.add_custom_button('Reassign', () => {
                show_employee_assign_dialog(frm);
            });
        }
		
		if (frappe.user.has_role('Employee')) {
			frm.set_df_property("from_date","read_only",0);
			frm.set_df_property("to_date","read_only",0);
		}
        else {
			frm.set_df_property("from_date","read_only",1);
			frm.set_df_property("to_date","read_only",1);
		}

        if (frappe.session.user !== "Administrator") {
            const fields_to_hide = [
                "section_break_7",
                "leave_approver",
                "custom_leave_approver_name1",
                "leave_approver_name",
                "custom_leave_approver",
                "custom_leave_approver_name",
                "follow_via_email",
                "leave_balance"
            ];
            fields_to_hide.forEach(field => {
                frm.set_df_property(field, "hidden", 1);
            });
        } else {
            // Show leave_balance only for Administrator
            frm.set_df_property("leave_balance", "hidden", 0);
        }

        // Apply floating holiday checkbox hide logic
        apply_floating_leaves_style(frm);
    },

    leave_type(frm) {
        // Re-run when Leave Type changes
        apply_floating_leaves_style(frm);
    },

    onload_post_render(frm) {
        // Ensure applied after render
        apply_floating_leaves_style(frm);
    }
});

function apply_floating_leaves_style(frm) {
    const fieldname = "custom_floating_leaves";
    const styleId = `hide-checks-${fieldname}`;
    let styleEl = document.getElementById(styleId);

    if ((frm.doc.leave_type || "").toLowerCase().trim() === "floating holiday") {
        if (!styleEl) {
            styleEl = document.createElement("style");
            styleEl.id = styleId;
            styleEl.innerHTML = `
                /* Hide header cell and entire first column (checkbox column) */
                .frappe-control[data-fieldname="${fieldname}"] .grid-heading-row th:first-child,
                .frappe-control[data-fieldname="${fieldname}"] .grid-row > .data-row > .col:first-child {
                    display: none !important;
                }
                .frappe-control[data-fieldname="${fieldname}"] .grid-heading-row th:last-child,
                .frappe-control[data-fieldname="${fieldname}"] .grid-row > .data-row > .col:last-child {
                    display: none !important;
                }
            `;
            document.head.appendChild(styleEl);
        }
    } else {
        if (styleEl) styleEl.remove();
    }
}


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

frappe.ui.form.on('Leave Application', {
    validate: function (frm) {
        return new Promise((resolve, reject) => {
            // --- Pay Cycle Validation First ---
            if (!frappe.user.has_role("Administrator")) {
                let today = frappe.datetime.get_today();
                let currentDate = moment(today, "YYYY-MM-DD");

                function getPayCycle(referenceDate) {
                    let year = referenceDate.year();
                    let month = referenceDate.month() + 1;
                    if (referenceDate.date() < 16) {
                        month -= 1;
                    }
                    if (month === 0) {
                        month = 12;
                        year -= 1;
                    }
                    let startDate = moment(`${year}-${month}-16`, "YYYY-MM-DD");
                    let endDate = moment(startDate).add(1, 'month').date(15);
                    return { start: startDate, end: endDate };
                }

                let currentPayCycle = getPayCycle(currentDate);
                let previousPayCycle1 = getPayCycle(currentPayCycle.start.clone().subtract(1, 'month'));
                let previousPayCycle2 = getPayCycle(previousPayCycle1.start.clone().subtract(1, 'month'));
                let requestStartDate = previousPayCycle2.start;
                // let requestEndDate = currentPayCycle.end;

                let fromDate = moment(frm.doc.from_date, "YYYY-MM-DD");
                let toDate = moment(frm.doc.to_date, "YYYY-MM-DD");

                if (fromDate.isBefore(requestStartDate) || toDate.isBefore(requestStartDate)) {
                    frappe.msgprint("<b>Leave Applications are allowed only for the Current and Past Two Month Pay Cycles.</b>");
                    return reject(); // stop here
                }
            }

            // --- Existing Privilege Leave Validation ---
            if (!frm.doc.employee) {
                return resolve(); // no check if employee missing
            }

            if (["Privilege Leave for Confirmed Employees", "Privilege Leave for Employees on Probation"].includes(frm.doc.leave_type)) {
                let currentYear = parseInt(frappe.datetime.year_start().split("-")[0]);
                let start_of_year = `${currentYear}-01-01`;
                let end_of_year = `${currentYear}-12-31`;

                frappe.call({
                    method: "vastu.vastu.custom_scripts.leave_application.leave_application.get_remaining_privilege_leave",
                    args: {
                        employee: frm.doc.employee,
                        from_date: start_of_year,
                        to_date: end_of_year
                    },
                    callback: function (r) {
                        if (r.message) {
                            let remaining = r.message.remaining;
                            let annual_quota = r.message.annual_quota;
                            let taken = r.message.taken;

                            let applied_days = frm.doc.total_leave_days || 0;

                            if (applied_days > remaining) {
                                frappe.msgprint({
                                    title: __("Not Allowed"),
                                    indicator: "red",
                                    message: __(
                                        `You are trying to apply for <b>${applied_days}</b> days, 
                                        but only <b>${remaining}</b> days are remaining from your quota.<br>
                                        Please adjust your leave dates.`
                                    )
                                });
                                return reject();
                            }

                            frappe.confirm(
                                `Annual Quota: <b>${annual_quota}</b> days<br>
                                 Taken so far: <b>${taken}</b> days<br>
                                 Remaining: <b>${remaining}</b> days<br><br>
                                 Do you want to continue applying for leave?`,
                                function () {
                                    resolve(); // allow save
                                },
                                function () {
                                    reject(); // prevent save
                                }
                            );
                        } else {
                            resolve();
                        }
                    }
                });
            } else {
                resolve();
            }
        });
    }
});
