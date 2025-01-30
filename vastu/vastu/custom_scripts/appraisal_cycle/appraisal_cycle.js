// frappe.ui.form.on('Appraisal Cycle', {
//     custom_branch: function (frm) {
//         if (frm.doc.custom_branch && frm.doc.custom_branch.length > 0) {
//             let branch_names = frm.doc.custom_branch.map(row => row.branch_name); 

//             let branch_text = branch_names.join(', ');

//             frm.set_value('custom_branch_1', branch_text);
//         } else {
//             frm.set_value('custom_branch_1', '');
//         }
//     }
// });


// frappe.ui.form.on('Appraisal Cycle', {
//     onload: function (frm) {
//         frappe.call({
//             method: "vastu.vastu.custom_scripts.appraisal_cycle.appraisal_cycle.get_all_filters",
//             callback: function (response) {
//                 if (response.message[0]) {
//                     let custom_branch = response.message[0].map(branch => {
//                         return { branch_name: branch.name };
//                     });
//                     frm.set_value("custom_branch", custom_branch); 
//                 }

//                 if (response.message[1]) {
//                     let abbreviates = response.message[1].map(abbreviates => {
//                         return { abbreviates: abbreviates.abbreviates};
//                     });
//                     frm.set_value("custom_abbreviates", abbreviates); 
//                 }

//                 if (response.message[2]) {
//                     let custom_department = response.message[2].map(department => {
//                         return { department: department.name};
//                     });
//                     frm.set_value("custom_department", custom_department); 
//                 }

//                 if (response.message[3]) {
//                     let custom_designation = response.message[3].map(designation => {
//                         return { designation: designation.designation_name};
//                     });
//                     frm.set_value("custom_designation", custom_designation); 
//                 }
//             }
//         });
//     }
// });
