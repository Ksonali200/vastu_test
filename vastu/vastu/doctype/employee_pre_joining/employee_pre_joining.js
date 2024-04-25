// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Employee Pre Joining', {
	refresh: function(frm) {
		if((frappe.user.has_role('Pre joining approver')))
		{	
			frm.set_df_property('job_requisition', 'hidden', 0);
			frm.set_df_property('requested_by_email', 'hidden', 0);
			frm.set_df_property('requested_by_name', 'hidden', 0);
		}
	},

	onload: function(frm){
		if(!cur_frm.doc.personal_email_id || cur_frm.doc.personal_email_id == null || cur_frm.doc.personal_email_id == undefined){
			var user = frappe.session.user
			frm.set_value('personal_email_id', user);
		}
	}
});
