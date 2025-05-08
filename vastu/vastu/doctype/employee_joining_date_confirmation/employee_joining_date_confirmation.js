// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Employee Joining Date Confirmation', {
	// refresh: function(frm) {

	// }
	
});
// frappe.ui.form.on('Employee Joining Date Confirmation', {
//     before_save: function(frm) {
//         const fieldsToCheck = [
//             { field: 'applicant_name', label: 'Applicant Name' },
             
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
// });