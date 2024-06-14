// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

// For license information, please see license.txt

// for communication

frappe.ui.form.on("Job Applicant", {

	custom_l2_manager:function(frm){
		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_employee_code",
			args: {user:frm.doc.custom_l2_manager, 
			},
			callback: function (r) {
				if(r.message){
					frm.set_value('custom_l2_manager_code', r.message)
					frm.refresh_field('custom_l2_manager_code')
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
					frm.set_value('custom_l1_manager_code', r.message)
					frm.refresh_field('custom_l1_manager_code')
				}
			},
		});
	},

	custom_assessment_test: function(frm) {
		window.location.href = "https://pulse.vastucorp.com/hiring-assessment";
	},
	setup:function(frm){
		frappe.call({
			method: "vastu.vastu.custom_scripts.job_applicant.job_applicant.set_functional_head",
			callback: function(r) {
				if(r.message){
					frm.fields_dict["custom_functional_head"].get_query = function(frm){
						return {
							filters: {
								'name': ["in", r.message],
							}
						};
					};
				}
			}
		});
		set_cxo(frm)
		if (frappe.user.has_role("HR Manager")){
			frm.set_df_property("custom_assessment_test", "hidden", 0);
		}
		else{
			frm.set_df_property("custom_assessment_test", "hidden", 1);
		}
	}
});


function set_cxo(frm){
	frappe.call({
		method: "vastu.vastu.custom_scripts.job_applicant.job_applicant.set_cxo",
		callback: function(r) {
			if(r.message){
				frm.fields_dict["custom_cxo"].get_query = function(frm){
					return {
						filters: {
							'name': ["in", r.message],
						}
					};
				};
			}
		}
	});
}
