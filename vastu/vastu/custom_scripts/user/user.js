// frappe.ui.form.on("User",{
//     before_save: function(frm) {
//         const fieldsToCheck = [
//             { field: 'first_name', label: 'First Name' },
//             { field: 'last_name', label: 'Last Name' },
//             { field: 'middle_name', label: 'Middle Name' },
             
//         ];

//         const regex = /^[A-Za-z\s]+$/;
//         let invalidFields = [];

//         for (let field of fieldsToCheck) {
//             let fieldValue = frm.doc[field.field];
//             if (fieldValue && !regex.test(fieldValue)) {
//                 invalidFields.push(field.label);
//             }
//         }

//         if (invalidFields.length > 0) {
//             let message = __('Please enter only alphabets in the following field: ') + invalidFields.join(', ') + '. Special characters and numbers are not allowed.';
//             frappe.msgprint(message);
//             frappe.validated = false;
//         }
//     }


// })

frappe.ui.form.on('User', {
    onload: function(frm) {
        const allowed_roles = ['HR Manager', 'System Manager'];
        let has_permission = allowed_roles.some(role => frappe.user.has_role(role));

        if (!has_permission) {
            function disableSidebar() {
                // Hide timeline and comment box
                frm.timeline.wrapper.hide();
                frm.page.wrapper.find('.comment-box').hide();

                // Hide sidebar and toggle button
                frm.page.sidebar.hide();
                frm.page.wrapper.find('.sidebar-toggle').hide();

                // Clear sidebar content
                frm.page.sidebar.empty();

                // Disable sidebar toggle methods
                frm.page.sidebar.show = function () {};
                frm.page.sidebar.toggle = function () {};
            }

            // Initial sidebar disable
            disableSidebar();

            // Patch refresh method to re-disable
            frm.refresh = (function(original_refresh) {
                return function() {
                    original_refresh.apply(this, arguments);
                    disableSidebar();
                };
            })(frm.refresh);

            // Observe DOM changes and hide sidebar if it reappears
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
