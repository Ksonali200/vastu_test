// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Employee Pre Joining', {
	// refresh: function(frm) {
		
	// },

	onload: function(frm){
		if(!cur_frm.doc.personal_email_id || cur_frm.doc.personal_email_id == null || cur_frm.doc.personal_email_id == undefined){
			var user = frappe.session.user
			frm.set_value('personal_email_id', user);
		}
	}
});
