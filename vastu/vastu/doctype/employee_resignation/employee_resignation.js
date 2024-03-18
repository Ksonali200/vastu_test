// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Employee Resignation', {
	refresh: function(frm) {
		if (!frm.doc.resignation_date){
			frm.set_value('resignation_date', frappe.datetime.nowdate());
		}

		if (frappe.user.has_role('HR Manager')) {


		}
		else{
			console.log("0--0")
			if(frappe.user.has_role('Employee')){
				console.log("0--1")
				// frappe.msgprint("only Employee")
				frm.set_df_property('resignation_date', 'read_only', 1);
				frm.set_df_property('expected_relieving_date', 'read_only', 1);
				frm.set_df_property('reason_of_leaving', 'reqd', 1);
				frm.set_df_property('resignee_comment', 'reqd', 1);
				frm.set_df_property('upload_undertaking', 'reqd', 1);
				frm.set_df_property('declaration', 'reqd', 1);
				
				frm.set_df_property('resignation_type', 'read_only', 1);
				frm.set_df_property('reason_of_separation', 'read_only', 1);
				frm.set_df_property('future_hire', 'read_only', 1);
				frm.set_df_property('approved_relieving_date', 'read_only', 1);
				frm.set_df_property('documents', 'read_only', 1);
				
			}
		}
	},
	
	employee:function(frm){
		console.log("---",frm.doc.employee)
		

	},
	undertaking:function (frm) {

		return frappe.call({
			method: "vastu.vastu.doctype.employee_resignation.employee_resignation.download_file",
			callback: function (r) {
				console.log(r.message)
				let file_url = r.message;
				file_url = file_url.replace(/#/g, "%23");
				window.open(file_url);
			},
		});
	
	}
	
});

cur_frm.add_fetch("employee", "current_address", "current_address");
cur_frm.add_fetch("employee", "permanent_address", "permanent_address");
cur_frm.add_fetch("employee", "cell_number", "cell_number");
cur_frm.add_fetch("employee", "company_email", "company_email");
cur_frm.add_fetch("employee", "personal_email", "personal_email");
