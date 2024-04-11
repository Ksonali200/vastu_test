frappe.ui.form.on("Employee Onboarding",{
	job_applicant:function(frm){
		if(frm.doc.job_applicant){
			frappe.call({
				method: "vastu.vastu.custom_scripts.employee_onboarding.employee_onboarding.get_actual_joinig_date",
				args: {
					job_applicant:cur_frm.doc.job_applicant,
				},
				callback: function (r) {
					if (r.message != 0){
						frm.set_value('date_of_joining',r.message)
					}

				},
			});
		}
	},
	refresh: function(frm){
		// frm.remove_custom_button('Employee', 'Create');

		// frm.add_custom_button(__('Create Employee'), function () {
		// 	alert(frm.doc.custom_employee_pre_joning)
		// 	frappe.call({
		// 		method: "vastu.vastu.custom_scripts.employee_onboarding.employee_onboarding.get_pre_joining_data",
		// 		args: {
		// 			data:frm.doc.custom_employee_pre_joning,
		// 		},
		// 		callback: function (r) {
		// 			if (r.message != 0){
		// 				const name = frappe.model.make_new_doc_and_get_name("Employee", true);
		// 				frappe.run_serially([
		// 					() => frappe.set_route("form", "Employee", name),
		// 					() => {											
		// 						frappe.model.set_value("Employee", name, "name_as_per_aadhar", r.message.employee_name);
		// 						frappe.model.set_value("Employee", name, "first_name", r.message.first_name);
		// 						frappe.model.set_value("Employee", name, "middle_name", r.message.middle_name);
		// 						frappe.model.set_value("Employee", name, "last_name", r.message.last_name);
		// 						frappe.model.set_value("Employee", name, "personal_email", r.message.personal_email_id);
		// 						frappe.model.set_value("Employee", name, "date_of_joining", r.message.expected_doj);
		// 						frappe.model.set_value("Employee", name, "gender", r.message.gender);
		// 						frappe.model.set_value("Employee", name, "fathers_name", r.message.father_full_name);
		// 						frappe.model.set_value("Employee", name, "date_of_birth", r.message.date_of_birth);
		// 						frappe.model.set_value("Employee", name, "cell_number", r.message.contact_number);
		// 						frappe.model.set_value("Employee", name, "emergency_phone_number", r.message.emergency_contact_name);
		// 						frappe.model.set_value("Employee", name, "aadhar_number", r.message.aadhar_number);
		// 						frappe.model.set_value("Employee", name, "pan_number", r.message.pan_card_number);
		// 						frappe.model.set_value("Employee", name, "blood_group", r.message.blood_group);


		// 						frappe.model.set_value("Employee", name, "current_address", r.message.residential_address);
		// 						frappe.model.set_value("Employee", name, "permanent_address", r.message.permanent_address);
		// 						frappe.model.set_value("Employee", name, "city", r.message.city);
		// 						frappe.model.set_value("Employee", name, "state", r.message.state);
		// 						frappe.model.set_value("Employee", name, "bank_name", r.message.bank_name);
		// 						frappe.model.set_value("Employee", name, "bank_ac_no", r.message.bank_account_number);
		// 						frappe.model.set_value("Employee", name, "ifsc_code", r.message.bank_ifsc_code);
		// 						frappe.model.set_value("Employee", name, "marital_status", r.message.marital_status);
		// 						frappe.model.set_value("Employee", name, "marriage_date", r.message.date_of_marriage);
								
		// 					}
		// 				]);
		// 			}

		// 		},
		// 	});
		// })
	}
});

