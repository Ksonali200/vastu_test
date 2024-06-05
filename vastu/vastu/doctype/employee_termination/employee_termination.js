// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Employee Termination', {
	refresh: function(frm) {

		if (frm.doc.docstatus == 1){
			frm.add_custom_button(__('Create Employee Separation'), () => {
				frappe.model.open_mapped_doc({
					method: "vastu.vastu.doctype.employee_termination.employee_termination.create_employee_separation",
					frm: cur_frm
				})
			});
		}

	},

	// filter employee dropdown as per employee resignation Submited record
    // setup: function(frm) {
        
    //     frm.set_query("employee", function() {
    //         return {
    //             query: "vastu.vastu.doctype.employee_termination.employee_termination.filter_employee",
    //         };
    //     });

    // },  
});


// cur_frm.add_fetch("employee","scheduled_confirmation_date","offer_date");
// cur_frm.add_fetch("employee", "permanent_address", "permanent_address");
// cur_frm.add_fetch("employee", "cell_number", "cell_number");
cur_frm.add_fetch("employee", "company_email", "company_email");
cur_frm.add_fetch("employee", "personal_email", "personal_email");
cur_frm.add_fetch("termination_terms", "terms", "terms");