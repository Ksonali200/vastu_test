// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt
 

frappe.ui.form.on('Employee Joining Date Confirmation', {
	onload: function(frm){
		
	{if(frm.is_new())
		frappe.call({
			method: 'vastu.vastu.doctype.employee_pre_joining.employee_pre_joining.fetch_job_offer',
			args: {
				email_id: frm.doc.job_applicant
			},
			callback: function(r) {
				if (r.message) {
					console.log(r.message)
					frm.set_value('l1_manager', r.message.custom_l1_manager);
					frm.set_value('l1_manager_name', r.message.custom_l1_manager_name);
					frm.set_value('l1_manager_code', r.message.custom_l1_manager_code);

					frm.set_value('l2_manager_code', r.message.custom_l2_manager_code);
					frm.set_value('l2_manager_name', r.message.custom_l2_manager_name);
					frm.set_value('l2_manager', r.message.custom_l2_manager);

					frm.set_value('branch', r.message.custom_branchcost_center);
					frm.set_value('phone_number', r.message.phone_number);
					frm.set_value('actual_joining_date', r.message.custom_tentative_date_of_joining);

					frm.set_value('applicant_name', r.message.applicant_name);

						
					
						
				
				}
			}
			
	});
	}
	
	
},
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
frappe.ui.form.on("Employee Joining Date Confirmation", {
    setup: function(frm) {
		// console.log("ooooooooooooooooooooooo")
        frm.set_query("employee_pre_joining", function() {
            return {
                filters: {
                    job_applicant: frm.doc.job_applicant
                }
            };
        });
    }
});
// frappe.ui.form.on('Employee Joining Date Confirmation', {
//     before_save: function(frm) {
//         const fieldsToCheck = [
//             { field: 'applicant_name', label: 'Applicant Name' },
             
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
//             let message = __('Please enter only alphabets in the following field: ') + invalidFields.join(', ') + '. Special characters and numbers are not allowed.';
//             frappe.msgprint(message);
//             frappe.validated = false;
//         }
//     }
// });