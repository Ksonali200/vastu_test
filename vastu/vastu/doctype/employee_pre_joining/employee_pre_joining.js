// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt
frappe.ui.form.on('Employee Pre Joining', {
	l1_manager:function(frm){

		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_reports_to",
			args: {
				user:frm.doc.l1_manager,
			},
			callback: function (r) {
				frm.set_value('l1_manager_code',r.message)
			},
		});
	},
	l2_manager:function(frm){	
		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_employee_code",
			args: {user:frm.doc.l2_manager, 
			},
			callback: function (r) {
				if(r.message){
					frm.set_value('l2_manager_code', r.message[0])
					frm.refresh_field('l2_manager_code')
				}
			},
		});
	},
	refresh: function(frm) {
		// frm.add_custom_button(__('Employee Joining Date Confirmation'), function () {
        //     frappe.model.with_doctype('Employee Joining Date Confirmation', function() {
        //         var doc = frappe.model.get_new_doc('Employee Joining Date Confirmation');
        //         doc.employee_pre_joining = frm.doc.name;

        //         frappe.set_route('Form', 'Employee Joining Date Confirmation', doc.name);
        //     });
        // });
		{
			if (frappe.user.has_role('Applicant')){	
				$(".form-assignments").hide();
				$(".form-attachments").hide();
				$(".form-shared").hide();
				$(".form-tags").hide();
				$(".form-sidebar-stats").hide();
				$(".list-unstyled.sidebar-menu.text-muted").hide();
			}
		}
		
		
	},
	onload: function(frm){
		if(!cur_frm.doc.personal_email_id || cur_frm.doc.personal_email_id == null || cur_frm.doc.personal_email_id == undefined){
			var user = frappe.session.user
			frm.set_value('personal_email_id', user);
		}
		frappe.call({
                method: 'vastu.vastu.doctype.employee_pre_joining.employee_pre_joining.fetch_job_offer',
                args: {
                    email_id: frm.doc.personal_email_id
                },
                callback: function(r) {
                    if (r.message) {
                        console.log(r.message)
                        frm.set_value('job_applicant', r.message.job_applicant);
                        frm.set_value('hiring_manager', r.message.hiring_manager);
                        frm.set_value('hiring_manager_name', r.message.hiring_manager_name);
                        frm.set_value('employee_name', r.message.applicant_name);
                        frm.set_value('first_name', r.message.custom_first_name);
                        frm.set_value('gender', r.message.custom_gender);
                        frm.set_value('aadhar_number', r.message.custom_adhar_card_number);
                        frm.set_value('expected_doj', r.message.custom_tentative_date_of_joining);
                        frm.set_value('last_name', r.message.custom_last_name);
                        frm.set_value('date_of_birth', r.message.custom_date_of_birth);
                        frm.set_value('contact_number', r.message.phone_number);
                        frm.set_value('pan_card_number', r.message.custom_pan_card);
                        frm.set_value('job_requisition', r.message.job_requisition);

						frm.set_value('l1_manager', r.message.custom_l1_manager);
                        frm.set_value('l1_manager_name', r.message.custom_l1_manager_name);
                        frm.set_value('l1_manager_code', r.message.custom_l1_manager_code);

                        frm.set_value('l2_manager_code', r.message.custom_l2_manager);
						frm.set_value('l2_manager_name', r.message.custom_l2_manager_name);
						frm.set_value('l2_manager', r.message.custom_l2_manager_code);

                        frm.set_value('hr_manager', r.message.custom_zonal_branch_manager);
                        frm.set_value('hr_manager_name', r.message.custom_zonal_branch_manager_name);
						frm.set_value('hr_manager_email', r.message.custom_zonal_branch_manager_id);

						 
                    
                    }
                }
        });
        
	},
	custom_download_medical_fitness_form:function(frm){
		return frappe.call({
			method: "vastu.vastu.doctype.employee_pre_joining.employee_pre_joining.download_medical_fitness",
			args:{'company':frm.doc.company},
			callback: function (r) {
				let file_url = r.message;
				file_url = file_url.replace(/#/g, "%23");
				window.open(file_url);
			},
		});
	},
	custom_download_self_declaration_form:function(frm){
		return frappe.call({
			method: "vastu.vastu.doctype.employee_pre_joining.employee_pre_joining.download_self_declaration_form",
			args:{'company':frm.doc.company},
			callback: function (r) {
				let file_url = r.message;
				file_url = file_url.replace(/#/g, "%23");
				window.open(file_url);
			},
		});
	},
	custom_download_hr_compliance_form:function(frm){
		return frappe.call({
			method: "vastu.vastu.doctype.employee_pre_joining.employee_pre_joining.download_hr_form",
			args:{'company':frm.doc.company},
			callback: function (r) {
				let file_url = r.message;
				file_url = file_url.replace(/#/g, "%23");
				window.open(file_url);
			},
		});
	}
});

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
frappe.ui.form.on('Employee Pre Joining', {

	setup:function(frm){
		// if (frm.doc.employee_name)
			{
			if (frappe.user.has_role('Pre joining approver')){	
				
				frm.set_df_property('comments', 'read_only', 0);
			}

			else{
			
				frm.set_df_property('comments', 'read_only', 1);	
			}
			if (frappe.user.has_role('HR Manager')) {
            frm.set_df_property('section_break_inpml', 'hidden', 0);
			} else {
			frm.set_df_property('section_break_inpml', 'hidden', 1);
			}
			
		
		}

	},
	
});


frappe.ui.form.on('Employee Pre Joining', 'opt_mediclaim',function (frm, cdt, cdn){
	if(frm.doc.opt_mediclaim == "Single Parent"){
		// 	console.log(doc.opt_mediclaim)
			frm.fields_dict['custom_nominees'].grid.get_field('nominee_relation').get_query = function(doc, cdt, cdn) {
			var child = locals[cdt][cdn]; 
			
				return { 
					     filters:[ ['name1', 'in', ['Father','Mother']],]
					   } 
				}
		}
	
});

frappe.ui.form.on('Employee Pre Joining', 'parents',function (frm, cdt, cdn){
	if(frm.doc.parents == "Parents"){
			frm.fields_dict['custom_nominees'].grid.get_field('nominee_relation').get_query = function(doc, cdt, cdn) {
			var child = locals[cdt][cdn]; 
			
				return { 
					     filters:[ ['name1', 'in', ['Father','Mother']],]
					   } 
				}
		}

	if(frm.doc.parents == "Parent in-laws"){
		frm.fields_dict['custom_nominees'].grid.get_field('nominee_relation').get_query = function(doc, cdt, cdn) {
		var child = locals[cdt][cdn]; 
		
			return { 
						filters:[ ['name1', 'in', ['Father- in Law','Mother- in Law']],]
					} 
			}
	}	
	
});
// frappe.ui.form.on('Employee Pre Joining', {
//     refresh(frm) {
//         setTimeout(() => {
// 			cur_frm.page.remove_inner_button(__('Duplicate'),  __('...'));
//         }, 10);
//     }
// });
frappe.ui.form.on('Employee Pre Joining', {
    refresh: function(frm) {
        frm.page.menu.find('[data-label="Menu"],[data-label="Duplicate"]').parent().parent().remove();
		frm.page.menu.find('[data-label="Menu"],[data-label="Delete"]').parent().parent().remove();
		frm.page.menu.find('[data-label="Menu"],[data-label="Links"]').parent().parent().remove();
		frm.page.menu.find('[data-label="Menu"],[data-label="Email"]').parent().parent().remove();
		frm.page.menu.find('[data-label="Menu"],[data-label="Print"]').parent().parent().remove();
		frm.page.menu.find('[data-label="Menu"],[data-label="Copy to Clipboard"]').parent().parent().remove();
    }
});
// frappe.ui.form.on('Employee Pre Joining', {
//     before_save: function(frm) {
//         const fieldsToCheck = [
//             { field: 'first_name', label: 'First Name' },
//             { field: 'last_name', label: 'Last Name' },
// 			{ field: 'fathers_name', label: 'Fathers Name' },
// 			{ field: 'emlpoyee_name', label: 'Employee Name (As per Aadhaar Card)'},
// 			{ field: 'mothers_maiden_full_name', label: 'Mother/ s Maiden Full Name' },
// 			{ field: 'emergency_contact_name', label: 'Emergency Contact Name'},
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

frappe.ui.form.on('Employee Pre Joining', {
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
frappe.ui.form.on('Employee Pre Joining', {
  before_workflow_action: function(frm) {
    if (frm.selected_workflow_action === 'Send Back') {
      frappe.prompt({
        label: __('Reason for Send Back'),
        fieldname: 'reason',
        fieldtype: 'Small Text',
        reqd: 1
      }, (values) => {
        frm.set_value('reason_for_send_back', values.reason);
        frm.save().then(() => {
          frm.workflow_action('Send Back');
        });
      });
      return false;
    }
  }
});

