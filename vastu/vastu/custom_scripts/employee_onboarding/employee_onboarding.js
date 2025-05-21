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
	

	},
	// before_save: function(frm) {
    //     const fieldsToCheck = [
    //         { field: 'employee_name', label: 'Employee Name' },
             
    //     ];

    //     const regex = /^[A-Za-z\s]+$/;
    //     let invalidFields = [];

    //     for (let field of fieldsToCheck) {
    //         let fieldValue = frm.doc[field.field];
    //         if (fieldValue && !regex.test(fieldValue)) {
    //             invalidFields.push(field.label);
    //         }
    //     }

    //     if (invalidFields.length > 0) {
    //         let message = __('Please enter only alphabets in the following field: ') + invalidFields.join(', ') + '. Special characters and numbers are not allowed.';
    //         frappe.msgprint(message);
    //         frappe.validated = false;
    //     }
    // }
});


frappe.ui.form.on('Employee Onboarding', {
    onload(frm) {
        const allowed_roles = ['HR Manager', 'System Manager'];
        const has_permission = allowed_roles.some(role => frappe.user.has_role(role));

        if (!has_permission) {
            function disableSidebar() {
                // Hide sidebar & toggle
                frm.page.sidebar.hide();
                frm.page.wrapper.find('.sidebar-toggle').hide();

                // Remove content inside sidebar (extra safety)
                frm.page.sidebar.empty();

                // Block show/toggle permanently
                frm.page.sidebar.show = function () {};
                frm.page.sidebar.toggle = function () {};
            }

            // Initial call
            disableSidebar();

            // Reapply when form is refreshed
            frm.refresh = (function(original_refresh) {
                return function() {
                    original_refresh.apply(this, arguments);
                    disableSidebar();
                };
            })(frm.refresh);

            // Watch for DOM changes and hide sidebar again if shown
            const observer = new MutationObserver(() => {
                if (frm.page.sidebar.is(':visible')) {
                    disableSidebar();
                }
            });

            observer.observe(frm.page.wrapper[0], {
                childList: true,
                subtree: true,
            });
        }
    }
});
