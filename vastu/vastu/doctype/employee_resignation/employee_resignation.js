// frappe.ui.form.on('Employee Resignation', {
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

frappe.ui.form.on('Employee Resignation', {
    validate: function(frm) {
        if (!frm.confirmed_save) {
            frappe.validated = false; 
            frappe.confirm(
                'Are you sure you want to submit <b>'+ frm.doc.employee +' - '+ frm.doc.employee_name + '</b> resignation ?',
                function() {
                    frm.confirmed_save = true; 
                    frm.save(); 
                },
                function() {
                    frappe.msgprint('Save operation cancelled.');
                }
            );
        } else {
            frm.confirmed_save = false;
        }
    }
});


frappe.ui.form.on('Employee Resignation', {
	refresh: function(frm) {
        if (
            !frm.is_new() &&
            (frappe.user_roles.includes("HR Manager") || frappe.user_roles.includes("System Manager"))
        ) {
            frm.add_custom_button('Reassign', () => {
                show_employee_assign_dialog(frm);
            });
        }

		if (frappe.user.has_role('HR Manager') || frappe.user.has_role('L1 Manager') || frappe.user.has_role('L2 Manager')){

			if (frm.doc.resignation_type =="Voluntary"){

				frm.set_query("reason_of_saperation", function() {

					return {
						filters: {
							resignation_type: frm.doc.resignation_type
						}
					};
				});

			}
		}
		
		if (frm.doc.docstatus == 1){
			if (frappe.user.has_role('HR Manager')){
				frm.add_custom_button(__('Create Employee Separation'), () => {
					frappe.call({
						// frm: cur_frm,
						method: "vastu.vastu.doctype.employee_resignation.employee_resignation.create_employee_separation",
						args: {
							  employee : frm.doc.name,
						},
						callback: function (r) {
							console.log(r)
							frappe.set_route("Form", "Employee Separation", r.message)
							
						}
						
					})
				});
			}	
		}

        if (frappe.session.user === frm.doc.l1_manager || frappe.session.user === frm.doc.l2_manager) {
            frm.set_query('resignation_type', function() {
                return {
                    filters: {
                        name: 'Voluntary'
                    }
                };
            });
        }

		if (!frm.doc.resignation_date){
			frm.set_value('resignation_date', frappe.datetime.nowdate());
		}

		if(frappe.session.user == frm.doc.user_id){
			frm.set_df_property('resignation_type', 'read_only', 1);
			frm.set_df_property('reason_of_separation', 'read_only', 1);
			frm.set_df_property('approved_relieving_date', 'read_only', 1);
			frm.set_df_property('documents', 'read_only', 1);
			frm.set_df_property("future_hire","reqd",0)
			frm.set_df_property("future_hire","hidden",1)
			frm.set_df_property("hold_salary","hidden",1)
			frm.set_df_property("recover_days","hidden",1)
			frm.set_df_property("waive_off","hidden",1)
			frm.set_df_property('resignation_date', 'read_only', 1);
			frm.set_df_property('expected_relieving_date', 'read_only', 1);
			frm.set_df_property('reason_of_leaving', 'read_only', 0);
			frm.set_df_property('reason_of_leaving', 'reqd', 1);
			frm.set_df_property('resignee_comment', 'reqd', 1);
			frm.set_df_property('upload_undertaking', 'reqd', 1);
			frm.set_df_property('declaration', 'reqd', 1);
			frm.set_df_property('resignation_type', 'reqd', 0);
			frm.set_df_property('reason_of_separation', 'reqd', 0);	
			frm.set_df_property('future_hire', 'reqd', 0);
			frm.set_df_property('approved_relieving_date', 'reqd', 0);
			frm.set_df_property('declaration', 'read_only', 0);
			frm.set_df_property('declaration', 'reqd', 1);
			frm.set_df_property('resignee_comment', 'read_only', 0);
			frm.set_df_property('upload_undertaking', 'read_only', 0);	
		}
		// if(frappe.session.user == frm.doc.l1_manager){
		// else{
		// 	frm.set_df_property("future_hire","hidden",0)
		// 	frm.set_df_property("hold_salary","hidden",1)
		// 	frm.set_df_property("recover_days","hidden",0)
		// 	frm.set_df_property("recover_days","read_only",1)
		// 	frm.set_df_property("waive_off","hidden",0)
		// 	// frm.set_df_property("waive_off","reqd",1)
		// 	frm.set_df_property("future_hire","reqd",1)
		// 	frm.set_df_property('documents', 'read_only', 0);
		// 	frm.set_df_property('reason_of_separation', 'read_only', 0);
		// 	frm.set_df_property('reason_of_separation', 'reqd', 1);
		// 	frm.set_df_property('approved_relieving_date', 'read_only', 0);
		// 	frm.set_df_property('approved_relieving_date', 'reqd', 1);
		// 	frm.set_df_property('reason_of_leaving', 'read_only', 1);
		// 	frm.set_df_property('reason_of_leaving', 'reqd', 0);
		// 	frm.set_df_property('resignation_type', 'read_only', 0);
		// 	frm.set_df_property('resignation_type', 'reqd', 1);
		// 	frm.set_df_property('resignee_comment', 'read_only', 1);
		// 	frm.set_df_property('upload_undertaking', 'read_only', 1);
		// 	frm.set_df_property('declaration', 'read_only', 1);
		// 	frm.set_df_property('declaration', 'reqd', 0);
		// 		}

		if (
			frappe.session.user === frm.doc.l1_manager ||
			frappe.session.user === frm.doc.l2_manager ||
			frappe.session.user === frm.doc.hr_manager
		) {
			frappe.meta.get_docfields("Employee Resignation").forEach(df => {
				// Skip these fields (they should be editable)
				if ([
					"resignation_type",
					"reason_of_separation",
					"future_hire",
					"approved_relieving_date",
					"waive_off"
				].includes(df.fieldname)) {
					frm.set_df_property(df.fieldname, "read_only", 0);
					frm.set_df_property(df.fieldname, "reqd", 1);
				} else {
					frm.set_df_property(df.fieldname, "read_only", 1);
				}
			});

			// Unhide and mark necessary fields as required if needed
			frm.set_df_property("future_hire", "hidden", 0);
			frm.set_df_property("future_hire", "reqd", 1);
			frm.set_df_property("reason_of_separation", "reqd", 1);
			frm.set_df_property("approved_relieving_date", "reqd", 1);
		}

        if (frappe.user_roles.includes("HR Manager") 
            || frappe.user_roles.includes("System Manager") 
            || frappe.user_roles.includes("Administrator")) {
            
            // Lock only expected_relieving_date
            frm.set_df_property("expected_relieving_date", "read_only", 1);
            frm.set_df_property("resignation_date", "read_only", 0);
            frm.set_df_property("approved_relieving_date", "read_only", 0);
        }

		if(!frm.is_new()){
			if (frappe.user.has_role('HR Manager') || frappe.user.has_role('L1 Manager')){

				frappe.db.get_value('Employee Absconding', {'employee': frm.doc.employee}, 'name', (r) => {
					if (!r.name && frm.doc.resignation_type =="Absconding"){
						frm.add_custom_button(__('Record Employee Absconding'), () => {
							frappe.model.open_mapped_doc({
								method: "vastu.vastu.doctype.employee_resignation.employee_resignation.record_employee_absconding",
								frm: cur_frm
							})
						});
					}
				});

			}
		}
		if(frappe.session.user !== "Administrator") {
            frm.page.menu.find('[data-label="Duplicate"]').parent().hide();
            frm.page.menu.find('[data-label="Copy%20to%20Clipboard"]').parent().hide();
        }
	},
	
	employee:function(frm){
		if (frm.doc.employee){

			if(frappe.session.user == frm.doc.user_id){				
			
				frm.set_df_property('resignation_type', 'read_only', 1);
				frm.set_df_property('reason_of_separation', 'read_only', 1);
				frm.set_df_property('approved_relieving_date', 'read_only', 1);
				frm.set_df_property('documents', 'read_only', 1);
				frm.set_df_property("future_hire","reqd",0)
				frm.set_df_property("future_hire","hidden",1)
				frm.set_df_property("hold_salary","hidden",1)
				frm.set_df_property("recover_days","hidden",1)
				frm.set_df_property("waive_off","hidden",1)
				frm.set_df_property('resignation_date', 'read_only', 1);
				frm.set_df_property('expected_relieving_date', 'read_only', 1);
				frm.set_df_property('reason_of_leaving', 'read_only', 0);
				frm.set_df_property('reason_of_leaving', 'reqd', 1);
				frm.set_df_property('resignee_comment', 'reqd', 1);
				frm.set_df_property('upload_undertaking', 'reqd', 1);
				frm.set_df_property('declaration', 'reqd', 1);
				frm.set_df_property('resignation_type', 'reqd', 0);
				frm.set_df_property('reason_of_separation', 'reqd', 0);	
				frm.set_df_property('future_hire', 'reqd', 0);
				frm.set_df_property('approved_relieving_date', 'reqd', 0);
				frm.set_df_property('declaration', 'read_only', 0);
				frm.set_df_property('declaration', 'reqd', 1);
				frm.set_df_property('resignee_comment', 'read_only', 0);
				frm.set_df_property('upload_undertaking', 'read_only', 0);
			}
			else{
				frm.set_df_property("future_hire","hidden",0)
				frm.set_df_property("hold_salary","hidden",1)
				frm.set_df_property("recover_days","hidden",0)
				frm.set_df_property("waive_off","hidden",0)
				frm.set_df_property("future_hire","reqd",1)
				frm.set_df_property('documents', 'read_only', 0);
				frm.set_df_property('reason_of_separation', 'read_only', 0);
				frm.set_df_property('reason_of_separation', 'reqd', 1);
				frm.set_df_property('approved_relieving_date', 'read_only', 0);
				frm.set_df_property('approved_relieving_date', 'reqd', 1);
				frm.set_df_property('reason_of_leaving', 'read_only', 1);
				frm.set_df_property('reason_of_leaving', 'reqd', 0);
				frm.set_df_property('resignation_type', 'read_only', 0);
				frm.set_df_property('resignation_type', 'reqd', 1);
				frm.set_df_property('resignee_comment', 'read_only', 1);
				frm.set_df_property('upload_undertaking', 'read_only', 1);
				frm.set_df_property('declaration', 'read_only', 1);
				frm.set_df_property('declaration', 'reqd', 0);	
			}
			
		
			frappe.call({
				method: "vastu.vastu.doctype.employee_resignation.employee_resignation.validate_employee",
				args: {
					employee:frm.doc.employee
				},
				callback: function (r) {

					if (frappe.session.user == r.message){
						cur_frm.set_value("for_self",1)
					}
					else{
						cur_frm.set_value("for_self",0)
					}
				},
			});

			frappe.call({
				method: "vastu.vastu.doctype.employee_resignation.employee_resignation.expected_relieving_date",
				args: {
					resignation_date:frm.doc.resignation_date,
					employee:frm.doc.employee,
				},
				callback: function (r) {
					frm.set_value("expected_relieving_date",r.message)
				},
			});
		}
	},

	setup: function(frm){
		if (frappe.user.has_role('HR Manager') || frappe.user.has_role('L1 Manager') || frappe.user.has_role('L2 Manager')){

			// if (frm.doc.resignation_type =="Voluntary"){
				frm.set_query("reason_of_separation", function() {
					return {
						filters: {
							resignation_type: frm.doc.resignation_type
						}
					};
				});
			// }
				
		}	
	},	


	undertaking: function (frm) {
		return frappe.call({
			method: "vastu.vastu.doctype.employee_resignation.employee_resignation.download_file",
			args: {
				employee_id: frm.doc.employee
			},
			callback: function (r) {
				if (r.message) {
					let file_url = r.message;
					file_url = file_url.replace(/#/g, "%23");
					window.open(file_url);
				} else {
					frappe.msgprint("No undertaking template found.");
				}
			}
		});
	
	},
	validate:function(frm) {
		if(frm.doc.for_self ==1 && frm.doc.declaration !=1){
			frappe.throw("Please check confirmation")
		}

	},
	
});

cur_frm.add_fetch("employee", "current_address", "current_address");
cur_frm.add_fetch("employee", "permanent_address", "permanent_address");
cur_frm.add_fetch("employee", "cell_number", "cell_number");
cur_frm.add_fetch("employee", "company_email", "company_email");
cur_frm.add_fetch("employee", "personal_email", "personal_email");


cur_frm.fields_dict["employee"].get_query = function (doc) {
	if (frappe.user.has_role('HR Manager')){
		return {
			filters: {
				status: "Active"
			},
		};
	}
	else{
		return {
			filters: {
				status: "Active",
				user_id:frappe.session.user

			},
		};
	}
	
};



// frappe.ui.form.on("Employee Resignation", "resignation_type", function (frm, cdt, cdn) {
// if (frappe.user.has_role('HR Manager') || frappe.user.has_role('L1 Manager') || frappe.user.has_role('L2 Manager')){
// 	alert("2")
// 	if (frm.doc.resignation_type =="Voluntary"){
// 		alert("3")
// 		cur_frm.set_query("reason_of_saperation", function() {
// 			print("4")
// 			return {
// 				filters: {
// 					resignation_type: frm.doc.resignation_type
// 				}
// 			};
// 		});

// 	}
// }
// })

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
			let updates = {};

			if (values.l1_check && values.l1_manager_select) {
				updates['l1_manager'] = values.l1_manager_select;
				updates['l1_manager_name'] = dialog.l1_map?.[values.l1_manager_select] || '';
			}
			if (values.l2_check && values.l2_manager_select) {
				updates['l2_manager'] = values.l2_manager_select;
				updates['l2_manager_name'] = dialog.l2_map?.[values.l2_manager_select] || '';
			}
			if (values.hr_check && values.hr_manager_select) {
				updates['hr_manager'] = values.hr_manager_select;
				updates['hr_manager_name'] = dialog.hr_map?.[values.hr_manager_select] || '';
			}

			frappe.call({
				method: "vastu.vastu.doctype.employee_resignation.employee_resignation.force_assign_managers",
				args: {
					doctype: frm.doctype,
					docname: frm.docname,
					updates: updates
				}
			}).then(() => {
				frm.reload_doc();
				dialog.hide();
			});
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


frappe.ui.form.on('Employee Resignation', {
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
