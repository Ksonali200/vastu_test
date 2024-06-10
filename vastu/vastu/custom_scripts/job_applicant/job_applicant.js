// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

// For license information, please see license.txt

// for communication

frappe.ui.form.on("Job Applicant", {
	custom_assessment_test: function(frm) {
		console.log('*******************')
		window.location.href = "https://pulse.vastucorp.com/hiring-assessment";
	},
	setup:function(frm){
		if (frappe.user.has_role("HR Manager")){
			frm.set_df_property("custom_assessment_test", "hidden", 0);
		}
		else{
			frm.set_df_property("custom_assessment_test", "hidden", 1);
		}
	}
});
