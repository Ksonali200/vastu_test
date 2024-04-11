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
						frm.set_value('date_of_joining',r.message[0])
						frm.set_value('designation',r.message[1].designation)
						frm.set_value('custom_employee_pre_joning',r.message[2])
					}
				},
			});
		}
	},
	onload: function(frm, cdt, cdn) {
		frappe.call({
			method: "vastu.vastu.custom_scripts.employee_onboarding.employee_onboarding.fetch_task_status",
			args: {
				doc_name:frm.doc.name
			},
			callback: function (r) {
				if (r.message != 0){
					frm.refresh_field('activities')
				}

			},
		});

	}	
});

