// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Employee Details"] = {
	// frm.page.menu.find('[data-label="Menu"],[data-label="Edit"]').parent().parent().remove();
	"filters": [

	],
	"onload": function(report) {
		if(!frappe.user.has_role('System Manager')){
			$(".menu-btn-group").hide();
			$(".action-btn-group").hide();
			$('.page-actions .btn-primary').hide();
		}
	}
};

