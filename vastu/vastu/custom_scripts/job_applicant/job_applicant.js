frappe.ui.form.on('Job Applicant', {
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



frappe.ui.form.on("Job Applicant", {
	refresh(frm){
		if(!frm.is_new()){
			frappe.call({
				method: "vastu.vastu.custom_scripts.employee.employee.set_owner_name",
				args: {'owner':frm.doc.owner, 
				},
				callback: function (r) {
					if(r.message){
						frm.set_value('custom_owner_name', r.message)
					}
				},
			});

		}

		if(frappe.user.has_role('Hiring Manager') && !frappe.user.has_role('System Manager')){
			frm.set_df_property("custom_hike", "hidden", 0)
			frm.set_df_property("custom_first_name", "hidden", 1)
			frm.set_df_property("custom_last_name", "hidden", 1)
			frm.set_df_property("custom_age_in_years", "hidden", 1)

			frm.set_df_property("custom_date_of_birth", "hidden", 1)
			frm.set_df_property("custom_gender", "hidden", 1)
			frm.set_df_property("custom_organization_worked_for", "hidden", 1)
			frm.set_df_property("custom_current_organization", "hidden", 1)
			frm.set_df_property("custom_tenure_in_current_organization", "hidden", 1)
			frm.set_df_property("custom_average_tenure_in_last_company", "hidden", 1)
			frm.set_df_property("custom_current_ctc", "hidden", 1)
			frm.set_df_property("custom_housing_finance_experience_years", "hidden", 1)
			frm.set_df_property("custom_no_of_job_changes", "hidden", 1)
			frm.set_df_property("custom_last_hike", "hidden", 1)
			frm.set_df_property("custom_total_experience_years", "hidden", 1)
			frm.set_df_property("custom_type_of_hirings", "hidden", 0)
		}

		if(frappe.user.has_role('Recruiter') && !frappe.user.has_role('System Manager')){
			frm.set_df_property("custom_hike", "hidden", 0)
			frm.set_df_property("custom_last_hike", "hidden", 0)
			frm.set_df_property("custom_organization_worked_for", "hidden", 0)
			frm.set_df_property("custom_average_tenure_in_last_company", "hidden", 0)
			frm.set_df_property("custom_tenure_in_current_organization", "hidden", 0)
			frm.set_df_property("custom_current_organization", "hidden", 0)
			frm.set_df_property("custom_current_ctc", "hidden", 0)
			frm.set_df_property("custom_housing_finance_experience_years", "hidden", 0)
			frm.set_df_property("custom_no_of_job_changes", "hidden", 0)
			frm.set_df_property("custom_total_experience_years", "hidden", 0)
			frm.set_df_property("custom_type_of_hirings", "hidden", 0)
			frm.set_df_property("custom_highest_qualification", "read_only", 0)
			frm.set_df_property("phone_number", "read_only", 0)
			frm.set_df_property("custom_proposed_ctc", "read_only", 0)
			frm.set_df_property("custom_business_vertical", "read_only", 0)
			

		}

		if(!frappe.user.has_role('Recruiter') && !frappe.user.has_role('Offer Team') && !frappe.user.has_role('Hiring Manager') && !frappe.user.has_role('HR Manager') && !frappe.user.has_role('System Manager')){
			frm.set_df_property("custom_highest_qualification", "read_only", 1)
			frm.set_df_property("phone_number", "read_only", 1)
			frm.set_df_property("custom_proposed_ctc", "read_only", 1)
			frm.set_df_property("custom_business_vertical", "read_only", 1)
		}

		if(frappe.user.has_role('Offer Team') && !frappe.user.has_role('System Manager')){
			frm.set_df_property("custom_type_of_hirings", "hidden", 0)
			frm.set_df_property("custom_date_of_birth", "hidden", 0)
			frm.set_df_property("custom_age_in_years", "hidden", 0)
			frm.set_df_property("custom_gender", "hidden", 0)
			frm.set_df_property("custom_total_experience_years", "hidden", 0)

			frm.set_df_property("custom_hike", "hidden", 0)
			frm.set_df_property("custom_last_hike", "hidden", 0)
			frm.set_df_property("custom_organization_worked_for", "hidden", 0)
			frm.set_df_property("custom_average_tenure_in_last_company", "hidden", 0)
			frm.set_df_property("custom_tenure_in_current_organization", "hidden", 0)
			frm.set_df_property("custom_current_organization", "hidden", 0)
			frm.set_df_property("custom_current_ctc", "hidden", 0)
			frm.set_df_property("custom_housing_finance_experience_years", "hidden", 0)
			frm.set_df_property("custom_no_of_job_changes", "hidden", 0)
			frm.set_df_property("custom_highest_qualification", "read_only", 0)
			frm.set_df_property("phone_number", "read_only", 0)
			frm.set_df_property("custom_proposed_ctc", "read_only", 0)
			frm.set_df_property("custom_business_vertical", "read_only", 0)
		}
		// else{
		// 	frm.set_df_property("custom_date_of_birth", "hidden", 1)
		// 	frm.set_df_property("custom_age_in_years", "hidden", 1)
		// 	frm.set_df_property("custom_gender", "hidden", 1)
		// 	frm.set_df_property("custom_total_experience_years", "hidden", 1)
		// }


		if (frappe.user.has_role('HR Manager')){
			frm.set_df_property("custom_age_years", "read_only", 0)
			frm.set_df_property("custom_no_of_job_changes", "read_only", 0)
			frm.set_df_property("custom_organisations_worked_for", "read_only", 0)
			frm.set_df_property("custom_average_tenure_in_last_company", "read_only", 0)
			frm.set_df_property("custom_last_hike", "read_only", 0)
		}
		

		if (frappe.user.has_role('Hiring Manager') && !frappe.user.has_role('System Manager')){
			frm.set_df_property("custom_cxo", "hidden", 1)
			frm.set_df_property("custom_cfo_full_name", "hidden", 1)
			frm.set_df_property("custom_comments_by_cxo", "hidden", 1)
			frm.set_df_property("custom_comments_by_hr", "read_only", 1)
			frm.set_df_property("custom_comments_by_functional_head", "read_only", 1)
			frm.set_df_property("custom_comments_by_cxo", "read_only", 1)
		}
		else{
			frm.set_df_property("custom_comments_by_hr", "read_only", 0)
			frm.set_df_property("custom_comments_by_functional_head", "read_only", 0)
			frm.set_df_property("custom_comments_by_cxo", "read_only", 0)
		}
		
	},

	custom_branchcost_center:function(frm){
		frappe.call({
			method: "vastu.vastu.custom_scripts.job_applicant.job_applicant.set_hr_manager_details",
			args: {'custom_branchcost_center':frm.doc.custom_branchcost_center, 
			},
			callback: function (r) {
				if(r.message){
					frm.set_value('custom_zonal_branch_manager', r.message[0])
					frm.set_value('custom_zonal_branch_manager_name', r.message[1])
					frm.set_value('custom_zonal_branch_manager_id', r.message[2])

					frm.refresh_field('custom_zonal_branch_manager')
					frm.refresh_field('custom_zonal_branch_manager_name')
					frm.refresh_field('custom_zonal_branch_manager_id')
				}
			},
		});
	},
	
	custom_date_of_birth:function(frm){
		frappe.call({
			method: "vastu.vastu.custom_scripts.job_applicant.job_applicant.calculate_age_of_employee",
			args: {custom_date_of_birth:frm.doc.custom_date_of_birth, 
			},
			callback: function (r) {
				if(r.message){
					frm.set_value('custom_age_in_years', r.message)
				}
			},
		});
	},
	custom_l2_manager:function(frm){
		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_employee_code",
			args: {user:frm.doc.custom_l2_manager, 
			},
			callback: function (r) {
				console.log(r.message)
				if(r.message){
					frm.set_value('custom_l2_manager_code', r.message[0])
					frm.refresh_field('custom_l2_manager_code')
					frm.set_value('custom_l2_manager_name', r.message[1])
					frm.refresh_field('custom_l2_manager_name')
				}
			},
		});
	},
	custom_l1_manager:function(frm){
		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_employee_code",
			args: {user:frm.doc.custom_l1_manager, 
			},
			callback: function (r) {
				if(r.message){
					frm.set_value('custom_l1_manager_code', r.message[0])
					frm.refresh_field('custom_l1_manager_code')
					frm.set_value('custom_l1_manager_name', r.message[1])
					frm.refresh_field('custom_l1_manager_name')
				}
			},
		});
	},

	custom_interview_done_by:function(frm){
		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_employee_code",
			args: {user:frm.doc.custom_interview_done_by, 
			},
			callback: function (r) {
				if(r.message){
					frm.set_value('custom_interviewer_code', r.message)
					frm.refresh_field('custom_interviewer_code')
				}
			},
		});
	},

	custom_hiring_approved_by_functionalstate_head:function(frm){
		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_employee_code",
			args: {user:frm.doc.custom_hiring_approved_by_functionalstate_head, 
			},
			callback: function (r) {
				if(r.message){
					frm.set_value('custom_hiring_approver_code', r.message)
					frm.refresh_field('custom_hiring_approver_code')
				}
			},
		});
	},
	// custom_assessment_test: function(frm) {
	// 	window.location.href = "https://pulse.vastucorp.com/hiring-assessment";
	// },
	setup:function(frm){
		if(frm.doc.custom_designation_abbreviates == 'SM' || frm.doc.custom_designation_abbreviates == 'OFCR' || frm.doc.custom_designation_abbreviates == 'FOS'){
			// frm.set_df_property("custom_assessment_test", "hidden", 0);
			// frm.set_value("custom_is_assessment", 'Yes')
			frm.set_df_property("custom_test_result", "reqd", frm.doc.custom_test_result ? 0 : 1);
			frm.set_df_property("custom_test", "reqd", frm.doc.custom_test ? 0 : 1);
		}
		else{
			// frm.set_df_property("custom_assessment_test", "hidden", 1);
			// frm.set_value("custom_is_assessment", 'No')
			frm.set_df_property("custom_test_result", "reqd", frm.doc.custom_test_result ? 1 : 0);
			frm.set_df_property("custom_test", "reqd", frm.doc.custom_test ? 1 : 0);
		}
		
		if(frappe.session.user == 'Administrator'){
			// frm.set_df_property("custom_functional_head", "hidden", 0)
			frm.set_df_property("custom_cxo", "hidden", 0)
		}
		else if(frappe.user.has_role('Hiring Manager') && !frappe.user.has_role('HR Manager') && frappe.session.user != 'Administrator'){
			// frm.set_df_property("custom_functional_head", "hidden", 1)
			frm.set_df_property("custom_cxo", "hidden", 1)
		}
		else if(frappe.user.has_role('Functional Head')){
			frm.set_df_property("custom_cxo", "hidden", 1)
		}
		else if(frappe.user.has_role('HR Manager')){
			// frm.set_df_property("custom_functional_head", "hidden", 0)
			frm.set_df_property("custom_cxo", "hidden", 0)
		}
	},
	before_save:function(frm){
		if(frappe.session.user == 'Administrator'){
			// frm.set_df_property("custom_functional_head", "hidden", 0)
			frm.set_df_property("custom_cxo", "hidden", 0)
		}
		else if(frappe.user.has_role('Hiring Manager') && !frappe.user.has_role('HR Manager') && frappe.session.user != 'Administrator'){
			// frm.set_df_property("custom_functional_head", "hidden", 1)
			frm.set_df_property("custom_cxo", "hidden", 1)
		}
		else if(frappe.user.has_role('Functional Head')){
			frm.set_df_property("custom_cxo", "hidden", 1)
		}
		else if(frappe.user.has_role('HR Manager')){
			// frm.set_df_property("custom_functional_head", "hidden", 0)
			frm.set_df_property("custom_cxo", "hidden", 0)
		}

		// if(!frm.is_new()){
		// 	set_assessment_test_button(frm)
		// 	frappe.call({
		// 		method: "vastu.vastu.custom_scripts.employee.employee.set_owner_name",
		// 		args: {'owner':frm.doc.owner, 
		// 		},
		// 		callback: function (r) {
		// 			if(r.message){
		// 				frm.set_value('custom_owner_name', r.message)
		// 			}
		// 		},
		// 	});
		// }

		if(frappe.user.has_role('Hiring Manager')){
			frm.set_df_property("custom_hike", "hidden", 0)
			// frm.set_df_property("custom_functional_head", "hidden", 1)
			frm.set_df_property("custom_cxo", "hidden", 1)

		}
		if(!frm.doc.__islocal){
			if(frm.doc.workflow_state == 'Draft'){
				if(frappe.user.has_role('Hiring Manager')){
					// frm.set_df_property("custom_functional_head", "hidden", 1)
					frm.set_df_property("custom_cxo", "hidden", 1)
				}
				if(frappe.user.has_role('Functional Head')){
					frm.set_df_property("custom_cxo", "hidden", 1)
				}
				// if(frm.doc.designation){
				// 	set_assessment_test_button(frm)
				// }
			}
			// else{
			// 	frm.set_df_property("custom_assessment_test", "hidden", 1);	
			// }
		}
		const fieldsToCheck = [
            { field: 'applicant_name', label: 'Candidates Name as per Aadhar' },
			{ field: 'custom_first_name', label: 'First Name' },
			{ field: 'custom_last_name', label: 'Last Name' },
             
        ];

        // const regex = /^[A-Za-z\s]+$/;
        // let invalidFields = [];

        // for (let field of fieldsToCheck) {
        //     let fieldValue = frm.doc[field.field];
        //     if (fieldValue && !regex.test(fieldValue)) {
        //         invalidFields.push(field.label);
        //     }
        // }

        // if (invalidFields.length > 0) {
        //     let message = __('Please enter only alphabets in the following field: ') +invalidFields.join(', ') + '. Special characters and numbers are not allowed.';
        //     frappe.msgprint(message);
        //     frappe.validated = false;
        // }
	},
	// after_save(frm){
	// 	set_assessment_test_button(frm)
	// },
	designation:function(frm){
		if(!frm.doc.__islocal){
			if(frm.doc.designation){
				if(frm.doc.custom_designation_abbreviates == 'SM' || frm.doc.custom_designation_abbreviates == 'OFCR' || frm.doc.custom_designation_abbreviates == 'FOS'){
					// frm.set_df_property("custom_assessment_test", "hidden", 0);
					// frm.set_value("custom_is_assessment", 'Yes')
					frm.set_df_property("custom_test_result", "reqd", frm.doc.custom_test_result ? 0 : 1);
					frm.set_df_property("custom_test", "reqd", frm.doc.custom_test ? 0 : 1);
				}
				else{
					// frm.set_df_property("custom_assessment_test", "hidden", 1);
					// frm.set_value("custom_is_assessment", 'No')
					frm.set_df_property("custom_test_result", "reqd", frm.doc.custom_test_result ? 1 : 0);
					frm.set_df_property("custom_test", "reqd", frm.doc.custom_test ? 1 : 0);
				}
				// set_assessment_test_button(frm)
			}
		}
	},
	onload:function(frm){
		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.set_owner_name",
			args: {'owner':frm.doc.owner, 
			},
			callback: function (r) {
				if(r.message){
					frm.set_value('custom_owner_name', r.message)
				}
			},
		});

		if(frappe.session.user == 'Administrator'){
			// frm.set_df_property("custom_functional_head", "hidden", 0)
			frm.set_df_property("custom_cxo", "hidden", 0)
		}
		else if(frappe.user.has_role('Hiring Manager') && !frappe.user.has_role('HR Manager') && frappe.session.user != 'Administrator'){
			// frm.set_df_property("custom_functional_head", "hidden", 1)
			frm.set_df_property("custom_cxo", "hidden", 1)
		}
		else if(frappe.user.has_role('Functional Head')){
			frm.set_df_property("custom_cxo", "hidden", 1)
		}
		else if(frappe.user.has_role('HR Manager')){
			// frm.set_df_property("custom_functional_head", "hidden", 0)
			frm.set_df_property("custom_cxo", "hidden", 0)
		}
				
		set_fieldwise_permissions(frm)
		
		// if(!frm.is_new()){
		// 	if(frm.doc.designation){
		// 		set_assessment_test_button(frm)
		// 	}
		// }
		if(frm.doc.custom_test_result == 'Fail'){
			frm.set_df_property("custom_allow_to_rejoin_test", "hidden", 0)	
		}
		else{
			frm.set_df_property("custom_allow_to_rejoin_test", "hidden", 1)	
		}


		if(frappe.user.has_role('Hiring Manager')){
            let options = frm.fields_dict.custom_highest_qualification.df.options.split("\n");

            let new_options = options.filter(option => option.trim() !== "Undergraduate");

            frm.set_df_property("custom_highest_qualification", "options", new_options.join("\n"));
        }
	}
});


// function set_cxo(frm){
// 	frappe.call({
// 		method: "vastu.vastu.custom_scripts.job_applicant.job_applicant.set_cxo",
// 		callback: function(r) {
// 			if(r.message){
// 				frm.fields_dict["custom_cxo"].get_query = function(frm){
// 					return {
// 						filters: {
// 							'name': ["in", r.message],
// 						}
// 					};
// 				};
// 			}
// 		}
// 	});
// }



// function set_assessment_test_button(frm){
// 	frappe.call({
// 		method: "vastu.vastu.custom_scripts.job_applicant.job_applicant.set_assessment_test_button_as_per_abbreviation",
// 		args:{"designation":frm.doc.designation,"job_applicant":frm.doc.email_id},
// 		callback: function(r) {
// 			if(r.message){
// 				frm.set_df_property("custom_assessment_test", "hidden", 0);
// 				frm.set_value("custom_is_assessment", 'Yes')
// 				frm.set_df_property("custom_test_result", "reqd", frm.doc.custom_test_result ? 0 : 1);
// 				frm.set_df_property("custom_test", "reqd", frm.doc.custom_test ? 0 : 1);
// 			}
// 			else{
// 				frm.set_df_property("custom_assessment_test", "hidden", 1);	
// 				frm.set_value("custom_is_assessment", 'No')
// 				frm.set_df_property("custom_test_result", "reqd",0);
// 				frm.set_df_property("custom_test", "reqd",0);
// 				/*frm.set_df_property("custom_assessment_test", "reqd", frm.doc.custom_assessment_test ? 1 : 0);*/
// 			}
// 		}
// 	});
// }


function set_fieldwise_permissions(frm){
	if(!frm.doc.__islocal){
		if (frappe.user.has_role('HR Manager')){
			frm.set_df_property("applicant_name", "read_only", 0)
			frm.set_df_property("email_id", "read_only", 0)
			frm.set_df_property("job_title", "read_only", 0)
			frm.set_df_property("custom_department", "read_only", 0)
			frm.set_df_property("status", "read_only", 0)
			frm.set_df_property("applicant_name", "read_only", 0)
			frm.set_df_property("country", "read_only", 0)
			frm.set_df_property("phone_number", "read_only", 0)
			frm.set_df_property("applicant_name", "read_only", 0)
			frm.set_df_property("lower_range", "read_only", 0)
			frm.set_df_property("upper_range", "read_only", 0)
			frm.set_df_property("job_requisition", "read_only", 0)
			frm.set_df_property("custom_company_roll", "read_only", 0)
			frm.set_df_property("custom_business_vertical", "read_only", 0)
			frm.set_df_property("custom_first_name", "read_only", 0)
			frm.set_df_property("custom_last_name", "read_only", 0)
			frm.set_df_property("custom_gender", "read_only", 0)
			frm.set_df_property("custom_highest_qualification", "read_only", 0)
			frm.set_df_property("custom_total_experience", "read_only", 0)
			frm.set_df_property("custom_housing_finance_experience_years", "read_only", 0)
			frm.set_df_property("custom_current_organization", "read_only", 0)
			frm.set_df_property("custom_tenure_in_current_organization", "read_only", 0)
			// frm.set_df_property("custom_hike", "read_only", 0)
			// frm.set_df_property("custom_hike", "reqd", 1)
			frm.set_df_property("custom_current_ctc", "read_only", 0)
			frm.set_df_property("custom_proposed_ctc", "read_only", 0)
			frm.set_df_property("custom_salary_slip__2", "read_only", 0)
			frm.set_df_property("custom_salary_slip___1", "read_only", 0)
			frm.set_df_property("custom_salary_slip__3", "read_only", 0)
			frm.set_df_property("custom_appointment_letter", "read_only", 0)
			frm.set_df_property("custom_comments_by_hr", "read_only", 0)
			frm.set_df_property("custom_comments_by_functional_head", "read_only", 0)
			frm.set_df_property("custom_comments_by_cxo", "read_only", 0)
			frm.set_df_property("custom_functional_head", "read_only", 0)
			frm.set_df_property("custom_cxo", "read_only", 0)
		}
		else{

			
			frm.set_df_property("applicant_name", "read_only", 1)
			frm.set_df_property("email_id", "read_only", 1)
			frm.set_df_property("job_title", "read_only", 1)
			frm.set_df_property("custom_department", "read_only", 1)
			frm.set_df_property("status", "read_only", 1)
			frm.set_df_property("applicant_name", "read_only", 1)
			frm.set_df_property("country", "read_only", 1)
			frm.set_df_property("applicant_name", "read_only", 1)
			frm.set_df_property("lower_range", "read_only", 1)
			frm.set_df_property("upper_range", "read_only", 1)
			frm.set_df_property("job_requisition", "read_only", 1)
			frm.set_df_property("custom_company_roll", "read_only", 1)
			frm.set_df_property("custom_business_vertical", "read_only", 1)
			frm.set_df_property("custom_first_name", "read_only", 1)
			frm.set_df_property("custom_last_name", "read_only", 1)
			frm.set_df_property("custom_gender", "read_only", 1)
			frm.set_df_property("custom_total_experience", "read_only", 1)
			// frm.set_df_property("custom_housing_finance_experience_years", "read_only", 1)
			// frm.set_df_property("custom_current_organization", "read_only", 1)
			// frm.set_df_property("custom_tenure_in_current_organization", "read_only", 1)
			// frm.set_df_property("custom_hike", "read_only", 1)
			// frm.set_df_property("custom_current_ctc", "read_only", 1)

			// frm.set_df_property("custom_highest_qualification", "read_only", 1)
			// frm.set_df_property("phone_number", "read_only", 1)
			// frm.set_df_property("custom_proposed_ctc", "read_only", 1)

			frm.set_df_property("custom_salary_slip__2", "read_only", 1)
			frm.set_df_property("custom_salary_slip___1", "read_only", 1)
			frm.set_df_property("custom_salary_slip__3", "read_only", 1)
			// frm.set_df_property("custom_appointment_letter", "read_only", 1)
			frm.set_df_property("custom_comments_by_hr", "read_only", 0)
			frm.set_df_property("custom_comments_by_functional_head", "read_only", 0)
			frm.set_df_property("custom_comments_by_cxo", "read_only", 0)
			// frm.set_df_property("custom_functional_head", "read_only", 1)
			frm.set_df_property("custom_cxo", "read_only", 1)
		}
	}
}

cur_frm.fields_dict["designation"].get_query = function(doc){
	if(frappe.user.has_role('Hiring Manager')){
		return {
			filters: {
				'custom_hide_all_designation': 0,
			}
		}
	}
	else{
		return {
			filters: {
			}
		}
	}
	
};

cur_frm.fields_dict["custom_branchcost_center"].get_query = function(doc){
	return {
		filters: {
			'status': "Active",
	    }
	}
};

cur_frm.fields_dict["custom_employee_code_of_ex_employee_"].get_query = function (doc) {
	return {
		filters: {
			status: ["not in", ["Active","Resigned","Suspended","Left"]],
		},
	};
};

// cur_frm.fields_dict["custom_functional_head"].get_query = function(doc){
// 	return {
// 		query:"vastu.vastu.custom_scripts.job_applicant.job_applicant.role_wise_users",
// 		filters: {
// 			'role': "Functional Head",
// 			'enabled': 1,
// 		}
// 	}
// }

cur_frm.fields_dict["custom_cxo"].get_query = function(doc){
	return {
		query:"vastu.vastu.custom_scripts.job_applicant.job_applicant.role_wise_users",
		filters: {
			'role': "CFO",
			'enabled': 1,
		}
	}
}

cur_frm.fields_dict["custom_interview_done_by"].get_query = function(doc){
	return {
		query:"vastu.vastu.custom_scripts.job_applicant.job_applicant.role_wise_users",
		filters: {
			'role': "L1 Manager",
			'enabled': 1,
		}
	}
}

cur_frm.fields_dict["custom_hiring_approved_by_functionalstate_head"].get_query = function(doc){
	return {
		query:"vastu.vastu.custom_scripts.job_applicant.job_applicant.role_wise_users",
		filters: {
			'role': "L2 Manager",
			'enabled': 1,
		}
	}
}

cur_frm.fields_dict["custom_l1_manager"].get_query = function(doc){
	return {
		query:"vastu.vastu.custom_scripts.job_applicant.job_applicant.role_wise_users",
		filters: {
			'role': "L1 Manager",
			'enabled': 1,
			
		}
	}
}

cur_frm.fields_dict["custom_l2_manager"].get_query = function(doc){
	return {
		query:"vastu.vastu.custom_scripts.job_applicant.job_applicant.role_wise_users",
		filters: {
			'role': "L2 Manager",
			'enabled': 1,
		}
	}
}


frappe.ui.form.on('Job Applicant', {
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
