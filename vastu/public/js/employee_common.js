// window.show_bulk_reassign_dialog = function (selected_docs, listview) {
//     let isProcessing = false;

//     let dialog = new frappe.ui.Dialog({
//         title: 'Bulk Reassign Managers',
//         fields: [
//             {
//                 fieldname: 'l1_check',
//                 label: 'L1 Manager',
//                 fieldtype: 'Check',
//                 change: function () {
//                     if (dialog.get_value('l1_check')) {
//                         get_users_with_role('L1 Manager', function (users, user_map) {
//                             dialog.set_df_property('l1_manager_select', 'options', [''].concat(users));
//                             dialog.fields_dict['l1_manager_select'].refresh();
//                             dialog.l1_map = user_map;
//                         });
//                     }
//                 }
//             },
//             {
//                 fieldname: 'l1_manager_select',
//                 label: 'Select L1 Manager',
//                 fieldtype: 'Select',
//                 depends_on: 'eval:doc.l1_check',
//                 options: []
//             },
//             {
//                 fieldname: 'l2_check',
//                 label: 'L2 Manager',
//                 fieldtype: 'Check',
//                 change: function () {
//                     if (dialog.get_value('l2_check')) {
//                         get_users_with_role('L2 Manager', function (users, user_map) {
//                             dialog.set_df_property('l2_manager_select', 'options', [''].concat(users));
//                             dialog.fields_dict['l2_manager_select'].refresh();
//                             dialog.l2_map = user_map;
//                         });
//                     }
//                 }
//             },
//             {
//                 fieldname: 'l2_manager_select',
//                 label: 'Select L2 Manager',
//                 fieldtype: 'Select',
//                 depends_on: 'eval:doc.l2_check',
//                 options: []
//             },
//             {
//                 fieldname: 'hr_check',
//                 label: 'HR Manager',
//                 fieldtype: 'Check',
//                 change: function () {
//                     if (dialog.get_value('hr_check')) {
//                         get_users_with_role('HR Manager', function (users, user_map) {
//                             dialog.set_df_property('hr_manager_select', 'options', [''].concat(users));
//                             dialog.fields_dict['hr_manager_select'].refresh();
//                             dialog.hr_map = user_map;
//                         });
//                     }
//                 }
//             },
//             {
//                 fieldname: 'hr_manager_select',
//                 label: 'Select HR Manager',
//                 fieldtype: 'Select',
//                 depends_on: 'eval:doc.hr_check',
//                 options: []
//             }
//         ],
//         primary_action_label: 'Reassign',
//         primary_action(values) {
//             if (isProcessing) return;
//             isProcessing = true;

//             const primary_btn = dialog.get_primary_btn();
//             primary_btn.prop("disabled", true).text("Processing...");

//             frappe.call({
//                 method: 'vastu.api.bulk_reassign',
//                 args: {
//                     doctype_name: doctype_name,
//                     docs: selected_docs.map(doc => doc.name),
//                     assignments: {
//                         l1_check: values.l1_check,
//                         l1_manager: values.l1_manager_select,
//                         l2_check: values.l2_check,
//                         l2_manager: values.l2_manager_select,
//                         hr_check: values.hr_check,
//                         hr_manager: values.hr_manager_select
//                     }
//                 },
//                 callback: function (r) {
//                     if (!r.exc) {
//                         frappe.msgprint(__('Reassigned successfully'));
//                         dialog.hide();
//                         if (window.cur_list) {
//                             cur_list.refresh();
//                         }
//                     } else {
//                         frappe.msgprint(__('Something went wrong. Please try again.'));
//                         primary_btn.prop("disabled", false).text("Reassign");
//                         isProcessing = false;
//                     }
//                 },
//                 error: function () {
//                     frappe.msgprint(__('Server error occurred.'));
//                     primary_btn.prop("disabled", false).text("Reassign");
//                     isProcessing = false;
//                 }
//             });
//         }
//     });

//     dialog.show();
// };

window.show_bulk_reassign_dialog = function (selected_docs, listview, doctype_name) {
    let isProcessing = false;

    frappe.model.with_doctype(doctype_name, function () {
        const meta = frappe.get_meta(doctype_name);

        function has_field(meta, fieldname) {
            return meta.fields.some(f => f.fieldname === fieldname);
        }

        const has_l1 = has_field(meta, 'l1_manager') || has_field(meta, 'custom_l1_manager');
        const has_l2 = has_field(meta, 'l2_manager') || has_field(meta, 'custom_l2_manager');
        const has_hr = has_field(meta, 'hr_manager') || has_field(meta, 'custom_hr_manager');

        console.log({ has_l1, has_l2, has_hr });

        // Then dynamically build the dialog fields based on which fields exist
        // Step 2: Dynamically build fields array
        let fields = [];

        if (has_l1) {
            fields.push(
                {
                    fieldname: 'l1_check',
                    label: 'L1 Manager',
                    fieldtype: 'Check',
                    change: function () {
                        if (dialog.get_value('l1_check')) {
                            get_users_with_role('L1 Manager', function (users, user_map) {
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
                }
            );
        }

        if (has_l2) {
            fields.push(
                {
                    fieldname: 'l2_check',
                    label: 'L2 Manager',
                    fieldtype: 'Check',
                    change: function () {
                        if (dialog.get_value('l2_check')) {
                            get_users_with_role('L2 Manager', function (users, user_map) {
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
                }
            );
        }

        if (has_hr) {
            fields.push(
                {
                    fieldname: 'hr_check',
                    label: 'HR Manager',
                    fieldtype: 'Check',
                    change: function () {
                        if (dialog.get_value('hr_check')) {
                            get_users_with_role('HR Manager', function (users, user_map) {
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
                }
            );
        }

        // Step 3: Create and show dialog
        const dialog = new frappe.ui.Dialog({
            title: 'Bulk Reassign Managers',
            fields: fields,
            primary_action_label: 'Reassign',
            primary_action(values) {
                if (isProcessing) return;
                isProcessing = true;

                const primary_btn = dialog.get_primary_btn();
                primary_btn.prop("disabled", true).text("Processing...");

                frappe.call({
                    method: 'vastu.api.bulk_reassign',
                    args: {
                        doctype_name: doctype_name,
                        docs: selected_docs.map(doc => doc.name),
                        assignments: {
                            l1_check: values.l1_check,
                            l1_manager: values.l1_manager_select,
                            l2_check: values.l2_check,
                            l2_manager: values.l2_manager_select,
                            hr_check: values.hr_check,
                            hr_manager: values.hr_manager_select
                        }
                    },
                    callback: function (r) {
                        if (!r.exc) {
                            frappe.msgprint(__('Reassigned successfully'));
                            dialog.hide();
                            if (window.cur_list) {
                                cur_list.refresh();
                            }
                        } else {
                            frappe.msgprint(__('Something went wrong. Please try again.'));
                            primary_btn.prop("disabled", false).text("Reassign");
                            isProcessing = false;
                        }
                    },
                    error: function () {
                        frappe.msgprint(__('Server error occurred.'));
                        primary_btn.prop("disabled", false).text("Reassign");
                        isProcessing = false;
                    }
                });
            }
        });

        dialog.show();
    });
};


window.get_users_with_role = function (role, callback) {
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
};
