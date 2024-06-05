// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Employee Pre Joining', {
	
	refresh: function(frm) {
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
	}
});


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
		
		}
	},
	
});
