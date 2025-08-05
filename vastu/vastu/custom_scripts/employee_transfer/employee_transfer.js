frappe.ui.form.on('Employee Transfer', {
	refresh: function(frm) {
		// Show/hide checkbox based on HR
		if (frappe.session.user === frm.doc.custom_hr_manager) {
			frm.set_df_property('create_new_employee_id', 'hidden', 0);
		} else {
			frm.set_df_property("create_new_employee_id", "hidden", 1);
		}

		// Add Reassign button
		if (!frm.is_new() && (frappe.user_roles.includes("HR Manager") || frappe.user_roles.includes("System Manager"))) {
			frm.add_custom_button('Reassign', () => {
				show_employee_assign_dialog(frm);
			});
		}

		// Check for company transfer
		if (frappe.user.has_role("HR Manager")) {
			const has_company_transfer = frm.doc.transfer_details?.some(row => row.fieldname === "company");

			if (has_company_transfer) {
				frm.set_value("create_new_employee_id", 1);

				if (!frm.doc.new_employee_id && !frm.doc.new_user_id && !frm.doc.custom_new_company_email) {
					frappe.prompt(
						[
							{
								label: 'New Company Email',
								fieldname: 'custom_new_company_email',
								fieldtype: 'Data',
								reqd: 1
							}
						],
						function(values) {
							frm.set_value('custom_new_company_email', values.custom_new_company_email);
							frappe.msgprint(__('New Company Email has been set.'));
						},
						__('Enter New Company Email'),
						__('Submit')
					);
				}
			}
		}
	},

	validate: function(frm) {
		const is_hr = frappe.user.has_role("HR Manager");
		const has_company_transfer = frm.doc.transfer_details?.some(row => row.fieldname === "company");

		if (is_hr && has_company_transfer && !frm.doc.custom_new_company_email) {
			frappe.throw(__("Please enter <b>New Company Email</b> before submitting the form."));
		}
	}
});


frappe.ui.form.on("Employee Transfer", {
	setup: function (frm) {
        frm.set_query("employee", function () {
            return{
                query: "vastu.vastu.custom_scripts.employee_transfer.employee_transfer.filter_for_employee_transfer",
                filters: {
                    status: "Active",
					confirmation_status : ["in", ["On Probation", "Confirmed","Probation extended"]] 
                }
            }
        });
    },

	onload: function (frm) {
		if (frm.doc.__islocal && !frm.doc.amended_from) frm.trigger("clear_property_table");
	},

	employee: function (frm) {
		frm.trigger("clear_property_table");
	},

	clear_property_table: function (frm) {
		let table = frm.doctype == "Employee Promotion" ? "promotion_details" : "transfer_details";
		frm.clear_table(table);
		frm.refresh_field(table);

		frm.fields_dict[table].grid.wrapper.find(".grid-add-row").hide();
	},

	refresh: function (frm) {
		let table;
		if (frm.doctype == "Employee Promotion") {
			table = "promotion_details";
		} else if (frm.doctype == "Employee Transfer") {
			table = "transfer_details";
		}

		if (!table) return;

		frm.fields_dict[table].grid.wrapper.find(".grid-add-row").hide();
		frm.events.setup_employee_property_button(frm, table);
	},

	setup_employee_property_button: function (frm, table) {
		frm.fields_dict[table].grid.add_custom_button(__("New Employee Property"), () => {
			if (!frm.doc.employee) {
				frappe.msgprint(__("Please select Employee first."));
				return;
			}

			const allowed_fields = [];
			const exclude_fields = [
				"branch_name",
				"naming_series",
				"employee",
				"first_name",
				"middle_name",
				"last_name",
				"marital_status",
				"ctc",
				"employee_name",
				"status",
				"image",
				"gender",
				"date_of_birth",
				"date_of_joining",
				"lft",
				"rgt",
				"old_parent",
				"age", "salutation", "fathers_name", "name_as_per_aadhar", "custom_is_whatsapp_no", "exit_manager", "custom_abbreviation",
				"user_id",
				"create_user_permission",
				"abbreviates",
				"employment_type",
				"custom_is_geo_fencings",
				"previous_l1_manager",
				"previous_reports_to",
				"previous_l2_manager",
				"previous_hr_manager",
				"previous_exit_manager",
				"city",
				"area",
				"state_bifurcation",
				"state",
				"zone",
				"custom_citizenship",
				"grade",
				"custom_is_geo_fencing",
				"job_applicant",
				"scheduled_confirmation_date",
				"custom_employee_pre_joning",
				"entity_date_of_joining",
				"final_confirmation_date",
				"contract_end_date",
				"confirmation_status",
				"custom_probation_period",
				"notice_number_of_days",
				"date_of_retirement",
				"pip_status",
				"cell_number",
				"personal_email",
				"company_email",
				"prefered_contact_email",
				"prefered_email",
				"unsubscribed",
				"current_address",
				"current_accommodation_type",
				"permanent_address",
				"permanent_accommodation_type",
				"person_to_be_contacted",
				"emergency_phone_number",
				"relation",
				"attendance_device_id",
				"holiday_list",
				"default_shift",
				"expense_approver",
				"leave_approver",
				"shift_request_approver",
				"branch_cost_center",
				"ctc",
				"salary_currency",
				"salary_mode",
				"payroll_cost_center",
				"pan_number",
				"aadhar_number",
				"pf_applicable",
				"provident_fund_account",
				"uan_number",
				"pf_grosslimit",
				"food_card_number",
				"esic_applicable",
				"esi_number",
				"lwf_applicable",
				"nps_account_number",
				"bank_name",
				"bank_ac_no",
				"ifsc_code",
				"micr_code",
				"iban",
				"marital_status",
				"marriage_date",
				"custom_number_of_children",
				"family_background",
				"custom_mother_tongue",
				"blood_group",
				"health_details",
				"photo_uploaded",
				"is_disabled",
				"type_of_disability",
				"custom_percentage_of_disability",
				"custom_religion",
				"custom_family_details",
				"health_insurance_provider",
				"health_insurance_no",
				"custom_nominees",
				"passport_number",
				"valid_upto",
				"date_of_issue",
				"place_of_issue",
				"bio",
				"education",
				"resignation_letter_date",
				"relieving_date",
				"held_on",
				"new_workplace",
				"leave_encashed",
				"encashment_date",
				"reason_for_leaving",
				"function",
				"feedback",
				"lft",
				"rgt",
				"old_parent",
				"job_requisition",
				"custom_requested_by_email",
				"custom_requested_by_name",
				"custom_test",
				"sent_confirmation",
				"custom_api_key",
				"custom_api_secret"
			];

			const exclude_field_types = [
				"HTML",
				"Section Break",
				"Column Break",
				"Button",
				"Read Only",
				"Tab Break",
				"Table",
				"Attach",
				"Attach Image"
			];

			frappe.model.with_doctype("Employee", () => {
				const field_label_map = {};
				frappe.get_meta("Employee").fields.forEach((d) => {
					field_label_map[d.fieldname] =
						__(d.label, null, d.parent) + ` (${d.fieldname})`;
					if (
						!exclude_field_types.includes(d.fieldtype) &&
						!exclude_fields.includes(d.fieldname) &&
						!d.hidden &&
						!d.read_only
					) {
						allowed_fields.push({
							label: field_label_map[d.fieldname],
							value: d.fieldname,
						});
					}
				});

				show_dialog(frm, table, allowed_fields);
			});
		});
	},
});

var show_dialog = function (frm, table, field_labels) {
	console.log(field_labels);

	let allowed_roles = ['HR Manager', 'Administrator'];
	let is_authorized = allowed_roles.some(role => frappe.user.has_role(role));

	// Full field list with label and value
	let default_fields = [
		{ label: "Department (department)", value: "department" },
		{ label: "Branch (branch)", value: "branch" },
		{ label: "Company (company)", value: "company" },
		{ label: "State (state)", value: "state" },
		{ label: "Zone (zone)", value: "zone" },
		{ label: "Designation (designation)", value: "designation" },
		{ label: "L1 Manager (l1_manager)", value: "l1_manager" },
		{ label: "L2 Manager (l2_manager)", value: "l2_manager" }
	];

	let field_options = [];

	if (frappe.session.user === "Administrator") {
		field_options = field_labels;
	} else if (is_authorized) {
		field_options = default_fields;
	} else {
		// Hide company from non-HR/Non-Admin
		field_options = default_fields.filter(f => f.value !== "company");
	}

	var d = new frappe.ui.Dialog({
		title: "Update Property",
		fields: [
			{
				fieldname: "property",
				label: __("Select Property"),
				fieldtype: "Autocomplete",
				options: field_options.map(opt => opt.label),  // show label like "Company (company)"
			},
			{ fieldname: "current", fieldtype: "Data", label: __("Current"), read_only: true },
			{ fieldname: "new_value", fieldtype: "Data", label: __("New") },
		],
		primary_action_label: __("Add to Details"),
		primary_action: () => {
			d.get_primary_btn().attr("disabled", true);
			if (d.data) {
				d.data.new = d.get_values().new_value;
				add_to_details(frm, d, table);
			}
		},
	});

	d.fields_dict["property"].df.onchange = () => {
		const selected_label = d.get_values().property;

		// Find the selected field's value (actual fieldname)
		const selected = field_options.find(opt => opt.label === selected_label);
		const property = selected ? selected.value : null;

		d.data.fieldname = property;
		if (!property) return;

		frappe.call({
			method: "hrms.hr.utils.get_employee_field_property",
			args: { employee: frm.doc.employee, fieldname: property },
			callback: function (r) {
				if (r.message) {
					d.data.current = r.message.value;
					d.data.property = r.message.label;

					d.set_value("current", r.message.value);
					render_dynamic_field(d, r.message.datatype, r.message.options, property);
					d.get_primary_btn().attr("disabled", false);
				}
			},
		});
	};

	d.get_primary_btn().attr("disabled", true);
	d.data = {};
	d.show();
};

var render_dynamic_field = function (d, fieldtype, options, fieldname) {
	d.data.new = null;
	if(d.data.fieldname == "l1_manager" || d.data.fieldname == "l2_manager" || d.data.fieldname == "hr_manager"){
		var dynamic_field = frappe.ui.form.make_control({
		
			df: {
				fieldtype: fieldtype,
				fieldname: fieldname,
				options: options || "",
				label: __("New"),
				get_query: function () {
					return {
						query:"vastu.vastu.custom_scripts.employee_transfer.employee_transfer.role_wise_users",
						filters: {
							'role': d.data.fieldname,
							'enabled': 1,
						}
					}
				}
			},
			parent: d.fields_dict.new_value.wrapper,
			only_input: false,
		});
	}else{
		var dynamic_field = frappe.ui.form.make_control({
		
			df: {
				fieldtype: fieldtype,
				fieldname: fieldname,
				options: options || "",
				label: __("New"),
			},
			parent: d.fields_dict.new_value.wrapper,
			only_input: false,
		});
	}
	
	dynamic_field.make_input();
	d.replace_field("new_value", dynamic_field.df);
};

var add_to_details = function (frm, d, table) {
	let data = d.data;
	if (data.fieldname) {
		if (validate_duplicate(frm, table, data.fieldname)) {
			frappe.show_alert({ message: __("Property already added"), indicator: "orange" });
			return false;
		}
		if (data.current == data.new) {
			frappe.show_alert({ message: __("Nothing to change"), indicator: "orange" });
			d.get_primary_btn().attr("disabled", false);
			return false;
		}
		frm.add_child(table, {
			fieldname: data.fieldname,
			property: data.property,
			current: data.current,
			new: data.new,
		});
		frm.refresh_field(table);

		frm.fields_dict[table].grid.wrapper.find(".grid-add-row").hide();

		d.fields_dict.new_value.$wrapper.html("");
		d.set_value("property", "");
		d.set_value("current", "");
		frappe.show_alert({ message: __("Added to details"), indicator: "green" });
		d.data = {};
	} else {
		frappe.show_alert({ message: __("Value missing"), indicator: "red" });
	}
};

var validate_duplicate = function (frm, table, fieldname) {
	let duplicate = false;
	$.each(frm.doc[table], function (i, detail) {
		if (detail.fieldname === fieldname) {
			duplicate = true;
			return;
		}
	});
	return duplicate;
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


frappe.ui.form.on('Employee Transfer', {
    onload(frm) {
        // Sidebar Restriction for Non-HR & Non-Admin
        const allowed_roles = ['HR Manager', 'System Manager'];
        const has_permission = allowed_roles.some(role => frappe.user.has_role(role));

        if (!has_permission) {
            function disableSidebar() {
                frm.page.sidebar.hide();
                frm.page.wrapper.find('.sidebar-toggle').hide();
                frm.page.sidebar.empty();
                frm.page.sidebar.show = function () {};
                frm.page.sidebar.toggle = function () {};
            }

            disableSidebar();

            frm.refresh = (function(original_refresh) {
                return function() {
                    original_refresh.apply(this, arguments);
                    disableSidebar();
                };
            })(frm.refresh);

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
