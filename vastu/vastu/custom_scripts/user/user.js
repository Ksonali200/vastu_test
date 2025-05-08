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