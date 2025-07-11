frappe.ui.form.on('Employee', {
	refresh: function(frm) {
		{
			if (frappe.user.has_role('Employee') && !frappe.user.has_role('HR Manager')){
				$(".form-assignments").hide();
				$(".form-attachments").hide();
				$(".form-shared").hide();
				$(".form-tags").hide();
				$(".form-sidebar-stats").hide();
				$(".list-unstyled.sidebar-menu.text-muted").hide();
			}
		}
		
	},
});	

frappe.ui.form.on("Employee",{
	l2_manager:function(frm){	
		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_employee_code",
			args: {user:frm.doc.l2_manager, 
			},
			callback: function (r) {
				if(r.message){
					frm.set_value('custom_l2_manager_code', r.message[0])
					frm.refresh_field('custom_l2_manager_code')
				}
			},
		});
	},
	hr_manager:function(frm){
		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_employee_code",
			args: {user:frm.doc.hr_manager, 
			},
			callback: function (r) {
				if(r.message){
					frm.set_value('custom_hr_manager_code', r.message[0])
					frm.refresh_field('custom_hr_manager_code')
				}
			},
		});
	},

	exit_manager:function(frm){
		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_employee_code",
			args: {user:frm.doc.exit_manager, 
			},
			callback: function (r) {
				if(r.message){
					frm.set_value('custom_abbreviation', r.message[0])
					frm.refresh_field('custom_abbreviation')
				}
			},
		});
	},

	date_of_joining:function(frm){
		if(frm.doc.date_of_joining){
			frm.set_value('final_confirmation_date', frappe.datetime.add_months(frm.doc.date_of_joining, 12));
		}
	},
	
	confirmation_status:function(frm){
		if(frm.doc.confirmation_status == 'On Probation'){
			frm.set_value("notice_number_of_days", 60);
			// frm.set_value("notice_number_of_days", 90);
		}

		if(frm.doc.confirmation_status == 'Probation extended'){
			frm.set_value("notice_number_of_days", 60);
		}

		if(frm.doc.confirmation_status == 'Confirmed'){
			frm.set_value("notice_number_of_days", 90);
		}
		if(frm.doc.confirmation_status == 'Resigned'){
			frm.set_value("notice_number_of_days", 0);
		}
		if(frm.doc.confirmation_status == 'On Probation'){
			frm.set_value("custom_probation_period", 365);
		}
		if(frm.doc.confirmation_status == 'Confirmed'){
			frm.set_value("custom_probation_period", 0);
		}
		if(frm.doc.confirmation_status == 'Probation extended'){
			frm.set_value("custom_probation_period", 0);
		}
		
	},

	designation:function(frm){
		var abriv = ['FOS', 'SM']
		if(frm.doc.confirmation_status == 'On Probation' && abriv.includes(frm.doc.abbreviates)){
			frm.set_value("notice_number_of_days", 7);
		}

		else{

			if(frm.doc.confirmation_status == 'On Probation'){
				frm.set_value("notice_number_of_days", 60);
				// frm.set_value("notice_number_of_days", 90);
			}
	
			if(frm.doc.confirmation_status == 'Probation extended'){
				frm.set_value("notice_number_of_days", 60);
			}
	
			if(frm.doc.confirmation_status == 'Confirmed'){
				frm.set_value("notice_number_of_days", 90);
			}
			if(frm.doc.confirmation_status == 'Resigned'){
				frm.set_value("notice_number_of_days", 0);
			}
			if(frm.doc.confirmation_status == 'On Probation'){
				frm.set_value("custom_probation_period", 365);
			}
			if(frm.doc.confirmation_status == 'Confirmed'){
				frm.set_value("custom_probation_period", 0);
			}
			if(frm.doc.confirmation_status == 'Probation extended'){
				frm.set_value("custom_probation_period", 0);
			}
			if(frm.doc.confirmation_status == 'On Probation' && frm.doc.abbreviates == 'FOS'){
				frm.set_value("notice_number_of_days", 7);
			}
		}
	},

	date_of_birth:function(frm){
		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.calculate_age_of_employee",
			args: {date_of_birth:frm.doc.date_of_birth, 
			},
			callback: function (r) {
				if(r.message){
					frm.set_value('age', r.message)
				}
			},
		});
	},
	
	branch:function(frm){
		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_branch",
			args: {
				branch:frm.doc.branch,
				company:frm.doc.company
			},
			callback: function (r) {
				frm.set_value('branch_cost_center',r.message)
			},
		});
	},

	l1_manager:function(frm){

		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_reports_to",
			args: {
				user:frm.doc.l1_manager,
			},
			callback: function (r) {
				frm.set_value('reports_to',r.message)
			},
		});
	},

	marital_status:function(frm){
		if(frm.doc.marital_status == 'Single'){
			frm.set_df_property("marriage_date", "hidden", 1);
			frm.set_df_property("custom_number_of_children", "hidden", 1);
			frm.set_df_property("marriage_date", "reqd", 0);
		}
		else if(frm.doc.marital_status == 'Married'){
			frm.set_df_property("marriage_date", "hidden", 0);
			frm.set_df_property("marriage_date", "reqd", 1);
			frm.set_df_property("custom_number_of_children", "hidden", 0);
		}
		else{
			frm.set_df_property("marriage_date", "hidden", 1);
			frm.set_df_property("marriage_date", "reqd", 0);
			frm.set_df_property("custom_number_of_children", "hidden", 1);
		}
	},
 
	setup:function(frm){
		frm.fields_dict['department'].get_query = function(doc, cdt, cdn) { 
            return {
                filters: [
                    ['Department','is_group', '=', 1]
                ]
            }
        }
		if(frappe.user.has_role('HR Manager')){
			frm.set_df_property("custom_abbreviates", "hidden", 0);
			frm.set_df_property("custom_is_geo_fencing", "hidden",0);
		}
		else{
			frm.set_df_property("custom_abbreviates", "hidden", 1);
			frm.set_df_property("custom_is_geo_fencing", "hidden",1);
		}
	},

	sub_department:function(frm){
		if(frm.doc.sub_department){
			frappe.call({
				method: "vastu.vastu.custom_scripts.employee.employee.get_department",
				args: {'sub_department':frm.doc.sub_department},
				callback: function (r) {
					if(r.message){
						frm.set_value('department', r.message)
					}
				},
			});
		}
	},

	state:function(frm){
		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_holiday",
			args: {'state':frm.doc.state},
			callback: function (r) {
				if(r.message){
					frm.set_value('holiday_list', r.message)
				}
			},
		});
	},

	after_save:function(frm){
		if(!frm.is_new()){
			if(frm.doc.holiday_list){
				if(frm.doc.user_id){
					frappe.call({
						method: "vastu.vastu.custom_scripts.employee.employee.set_user_permissions",
						args: {'holiday_list':frm.doc.holiday_list, 'user_id':frm.doc.user_id},
					});
				}
			}
		}
	},
	holiday_list:function(frm){
		if(!frm.is_new()){
			if(frm.doc.holiday_list){
				if(frm.doc.user_id){
					frappe.call({
						method: "vastu.vastu.custom_scripts.employee.employee.set_user_permissions",
						args: {'holiday_list':frm.doc.holiday_list, 'user_id':frm.doc.user_id},
					});
				}
			}
		}
	},
	refresh: function(frm){
		if (frappe.user.has_role('HR Manager')) {
			frm.set_df_property("abbreviates","hidden",0)
		}
		if (frappe.user.has_role('Employee')) {
			frm.set_df_property("grade","hidden",1)
			frm.set_df_property("area","hidden",1)
		}
		
		if (frappe.user.has_role('Administrator') || frappe.user.has_role('HR Manager')) {
			frm.set_df_property("custom_travel_grade", "hidden", 0);
			frm.set_df_property("custom_travel_grade", "read_only", 0);
		} else {
			frm.set_df_property("custom_travel_grade", "hidden", 1);
			frm.set_df_property("custom_travel_grade", "read_only", 1);
		}
		
		frm.add_custom_button(__('Fetch Employee Pre Joining Data'), function () {
			frappe.call({
				method: "vastu.vastu.custom_scripts.employee.employee.get_pre_joining_data",
				args: {
					data:frm.doc.custom_employee_pre_joning,
				},
				callback: function (r) {

					frm.doc.name_as_per_aadhar = r.message.employee_name;
					frm.doc.first_name = r.message.first_name;
					frm.doc.middle_name = r.message.middle_name;
					frm.doc.last_name = r.message.last_name;
					frm.doc.personal_email = r.message.personal_email_id;
					frm.doc.date_of_joining = r.message.expected_doj;
					frm.doc.gender = r.message.gender;
					frm.doc.fathers_name = r.message.father_full_name;
					frm.doc.date_of_birth = r.message.date_of_birth;
					frm.doc.cell_number = r.message.contact_number;

					frm.doc.person_to_be_contacted = r.message.emergency_contact_name;
					frm.doc.emergency_phone_number = r.message.emergency_contact_number;
					frm.doc.relation = r.message.emergency_contact_relation;

					frm.doc.aadhar_number = r.message.aadhar_number;
					frm.doc.pan_number = r.message.pan_card_number;
					frm.doc.blood_group = r.message.blood_group;
					frm.doc.current_address = r.message.residential_address;
					frm.doc.permanent_address = r.message.permanent_address;
					frm.doc.city = r.message.city;
					frm.doc.state = r.message.state;

					frm.doc.bank_name = r.message.bank_name;
					frm.doc.bank_ac_no = r.message.bank_account_number;
					frm.doc.ifsc_code = r.message.bank_ifsc_code;
					frm.doc.uan_number = r.message.previous_company_uan;
					
					frm.doc.marital_status = r.message.marital_status;
					frm.doc.marriage_date = r.message.date_of_marriage;

					frm.doc.custom_cibil_report = r.message.cibil_report;
					frm.doc.custom_medical_fitness_certificate = r.message.medical_fitness_certificate;
					frm.doc.custom_resignation_acceptance_mail = r.message.resignation_acceptance_mail;
					frm.doc.custom_self_declaration = r.message.self_declaration;
					frm.doc.custom_cancelled_chequepassbook = r.message.cancelled_chequepassbook;
					frm.doc.custom_highest_education_certificate__marksheet = r.message.highest_education_certificate__marksheet;
					frm.doc.custom_hr_compliance_form = r.message.hr_compliance_form;
					frm.doc.custom_passport_size_photo = r.message.passport_size_photo;


					// Family Details Table
					frm.doc.custom_family_details = [];
					for (let i = 0; i < r.message.custom_family_details.length; i++) {
					frm.add_child('custom_family_details', {
						'full_name': r.message.custom_family_details[i].full_name,
						'date_of_birth': r.message.custom_family_details[i].date_of_birth,
						'age': r.message.custom_family_details[i].age,
						'gender': r.message.custom_family_details[i].gender,
						'relation': r.message.custom_family_details[i].relation,
					})}

					// Nominees Details Table
					frm.doc.custom_nominees = [];
					for (let i = 0; i < r.message.custom_nominees.length; i++) {
					frm.add_child('custom_nominees', {
						'nominee_name': r.message.custom_nominees[i].nominee_name,
						'nominee_relation': r.message.custom_nominees[i].nominee_relation,
						'nominee_dob': r.message.custom_nominees[i].nominee_dob,
						'nominee_gender': r.message.custom_nominees[i].nominee_gender,
						'nominee_': r.message.custom_nominees[i].nominee_,
					})}

					frm.refresh_field('custom_cibil_report')
					frm.refresh_field('custom_medical_fitness_certificate')
					frm.refresh_field('custom_resignation_acceptance_mail')
					frm.refresh_field('custom_self_declaration')
					frm.refresh_field('custom_cancelled_chequepassbook')
					frm.refresh_field('custom_highest_education_certificate__marksheet')
					frm.refresh_field('custom_hr_compliance_form')
					frm.refresh_field('custom_passport_size_photo')

					frm.refresh_field('name_as_per_aadhar')
					frm.refresh_field('first_name')
					frm.refresh_field('middle_name')
					frm.refresh_field('last_name')
					frm.refresh_field('personal_email')
					frm.refresh_field('date_of_joining')
					frm.refresh_field('gender')
					frm.refresh_field('fathers_name')
					frm.refresh_field('date_of_birth')
					frm.refresh_field('cell_number')
					
					frm.refresh_field('person_to_be_contacted')
					frm.refresh_field('emergency_phone_number')
					frm.refresh_field('relation')

					frm.refresh_field('aadhar_number')
					frm.refresh_field('pan_number')
					frm.refresh_field('blood_group')
					frm.refresh_field('current_address')
					frm.refresh_field('permanent_address')
					frm.refresh_field('city')
					frm.refresh_field('state')
					frm.refresh_field('bank_name')
					frm.refresh_field('bank_ac_no')
					frm.refresh_field('ifsc_code')
					frm.refresh_field('uan_number')
					frm.refresh_field('marital_status')
					frm.refresh_field('marriage_date')
					frm.refresh_field('custom_family_details')
					frm.refresh_field('custom_nominees')
				}
			});	



		}
	)}	
});


cur_frm.fields_dict["designation"].get_query = function(doc){
	return {
		filters: {
			'is_group': 0,
	    }
	}
};

cur_frm.fields_dict["branch"].get_query = function(doc){
	return {
		filters: {
			'status': "Active",
	    }
	}
};


cur_frm.fields_dict["l1_manager"].get_query = function(doc){
	return {
		query:"vastu.vastu.custom_scripts.employee.employee.role_wise_users",
		filters: {
			'role': "L1 Manager",
			'enabled': 1,
		}
	}
}

cur_frm.fields_dict["l2_manager"].get_query = function(doc){
	return {
		query:"vastu.vastu.custom_scripts.employee.employee.role_wise_users",
		filters: {
			'role': "L2 Manager",
			'enabled': 1,
		}
	}
}



cur_frm.fields_dict["hr_manager"].get_query = function(doc){
	return {
		query:"vastu.vastu.custom_scripts.employee.employee.role_wise_users",
		filters: {
			'role': "HR Manager",
			'enabled': 1,
		}
	}
}



cur_frm.fields_dict["exit_manager"].get_query = function(doc){
	return {
		query:"vastu.vastu.custom_scripts.employee.employee.role_wise_users",
		filters: {
			'role': "Functional Head",
			'enabled': 1,
		}
	}
}

// fetch HR Manager From Zone
frappe.ui.form.on('Employee', 
	{state:function(frm){
		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_hr_manager",
			args: {
				state:cur_frm.doc.state,
			},
			callback: function (r) {
				if (r.message){
					frm.doc.hr_manager = r.message[0]
					frm.doc.custom_hr_manager_code = r.message[1]
					frm.doc.hr_manager_name = r.message[2]
					frm.refresh_field('hr_manager')
					frm.refresh_field('custom_hr_manager_code')
					frm.refresh_field('hr_manager_name')
				}
			},
		});
	},
})

// frappe.ui.form.on('Employee', {
// 	zone:function(frm){
// 			frappe.call({
// 				method: "vastu.vastu.custom_scripts.employee.employee.get_hr_manager",
// 				args: {
// 					zone:cur_frm.doc.zone,
// 				},
// 				callback: function (r) {
// 					if (r.message){
// 						frm.doc.hr_manager = r.message[0]
// 						frm.doc.custom_hr_manager_code = r.message[1]
// 						frm.doc.hr_manager_name = r.message[2]
// 						frm.refresh_field('hr_manager')
// 						frm.refresh_field('custom_hr_manager_code')
// 						frm.refresh_field('hr_manager_name')
// 					}
// 				},
// 			});
// 	},
// })

frappe.ui.form.on("Employee", {
	refresh(frm){
		if (frappe.user.has_role('Employee') && !frappe.user.has_role('System Manager')){
			frm.set_df_property("abbreviates", "hidden", 1)
			frm.set_df_property("holiday_list", "hidden", 1)
			frm.set_df_property("default_shift", "hidden", 1)
			frm.set_df_property("state_bifurcation", "hidden", 1)
		}
		else{
			frm.set_df_property("abbreviates", "hidden", 0)
			// frm.set_df_property("abbreviates", "hidden", 0)
			// frm.set_df_property("abbreviates", "hidden", 0)
			frm.set_df_property("state_bifurcation", "hidden", 0)
		}
	},
})			



// frappe.ui.form.on("Employee", {
// 	refresh(frm){
		
// 		if (frappe.user.has_role('HR Manager')){
// 			frm.set_df_property("custom_is_whatsapp_no", "reqd", 0)
// 			frm.set_df_property("current_address", "reqd", 0)
// 			frm.set_df_property("permanent_address", "reqd", 0)
// 			frm.set_df_property("person_to_be_contacted", "reqd", 0)
// 			frm.set_df_property("emergency_phone_number", "reqd", 0)
// 			frm.set_df_property("relation", "reqd", 0)
// 		}
// 		else{
// 			frm.set_df_property("custom_is_whatsapp_no", "reqd", 1)
// 			frm.set_df_property("current_address", "reqd", 1)
// 			frm.set_df_property("permanent_address", "reqd", 1)
// 			frm.set_df_property("person_to_be_contacted", "reqd", 1)
// 			frm.set_df_property("emergency_phone_number", "reqd", 1)
// 			frm.set_df_property("relation", "reqd", 1)
// 		}
// 	},
// })			

// frappe.ui.form.on('Employee', {
//     before_save: function(frm) {
//         const fieldsToCheck = [
//             { field: 'first_name', label: 'First Name' },
//             { field: 'last_name', label: 'Last Name' },
// 			{ field: 'fathers_name', label: 'Fathers Name' },
//             { field: 'person_to_be_contacted', label: 'Emergency Contact Name' }
//         ];

//         const regex = /^[A-Za-z\s]+$/;
//         let invalidFields = [];

//         for (let field of fieldsToCheck) {
//             let fieldValue = frm.doc[field.field];
//             if (fieldValue && !regex.test(fieldValue)) {
//                 invalidFields.push(field.label);
//             }
//         }

//         if (invalidFields.length > 0) {
//             let message = __('Please enter only alphabets in the following fields: ') + invalidFields.join(', ') + '. Special characters and numbers are not allowed.';
//             frappe.msgprint(message);
//             frappe.validated = false;
//         }
//     }
// });






// frappe.ui.form.on('Employee', {
//     onload: function(frm) {
//         const allowed_roles = ['HR Manager', 'System Manager'];
//         let has_permission = false;
//         // Check each role
//         for (let role of allowed_roles) {
//             if (frappe.user.has_role(role)) {
//                 has_permission = true;
//                 break;
//             }
//         }
//         // Hide timeline if user doesn't have allowed roles
//         if (!has_permission) {
//             frm.timeline.wrapper.hide();
// 			frm.page.wrapper.find('.comment-box').hide();
//         }
//     }
// });


frappe.ui.form.on('Employee', {
    onload: function(frm) {
        const allowed_roles = ['HR Manager', 'System Manager'];
        let has_permission = false;

        // Check each role
        for (let role of allowed_roles) {
            if (frappe.user.has_role(role)) {
                has_permission = true;
                break;
            }
        }

        if (has_permission) {
            // Fetch and set Travel Grade options
            frappe.call({
                method: "frappe.client.get_list",
                args: {
                    doctype: "Travel Grade",
                    fields: ["name"],
                    limit_page_length: 1000
                },
                callback: function(r) {
                    if (r.message) {
                        const travel_grades = r.message.map(d => d.name);
                        frm.set_df_property('custom_travel_grade', 'options', travel_grades);
                        frm.set_df_property('custom_travel_grade', 'read_only', 0); // Make editable
                        frm.set_df_property('custom_travel_grade', 'hidden', 0);    // Show field
                    }
                }
            });
        } else {
            // Hide field and UI elements for unauthorized users
            frm.set_df_property('custom_travel_grade', 'read_only', 1); // Optional
            frm.set_df_property('custom_travel_grade', 'hidden', 1);    // Optional
            frm.timeline.wrapper.hide();
            frm.page.wrapper.find('.comment-box').hide();
            frm.page.sidebar.hide();
        }
    }
});
