frappe.ui.form.on("Employee Onboarding",{
	job_applicant:function(frm){
		if(frm.doc.job_applicant){
			frappe.call({
				method: "vastu.vastu.custom_scripts.employee_onboarding.employee_onboarding.get_actual_joinig_date",
				args: {
					job_applicant:frm.doc.job_applicant,
				},
				callback: function (r) {
					if (r.message != 0){
						frm.set_value('date_of_joining',r.message)
					}
					
				},
			});
		}
	},
});

