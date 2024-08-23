// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Employee Details"] = {
	"filters": [

	]
};

frappe.ui.form.on('Employee Details', {
    refresh: function(frm) {
        frm.page.menu.find('[data-label="Menu"],[data-label="Edit"]').parent().parent().remove();
		// frm.page.menu.find('[data-label="Menu"],[data-label="Delete"]').parent().parent().remove();
		// frm.page.menu.find('[data-label="Menu"],[data-label="Links"]').parent().parent().remove();
		// frm.page.menu.find('[data-label="Menu"],[data-label="Email"]').parent().parent().remove();
		// frm.page.menu.find('[data-label="Menu"],[data-label="Print"]').parent().parent().remove();
		// frm.page.menu.find('[data-label="Menu"],[data-label="Copy to Clipboard"]').parent().parent().remove();
    }
});