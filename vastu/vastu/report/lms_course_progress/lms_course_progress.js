// // Copyright (c) 2025, Indictarns and contributors
// // For license information, please see license.txt
// /* eslint-disable */

// // frappe.query_reports["LMS Course Progress"] = {
// // 	"filters": [

// // 	]
// // };

// frappe.query_reports["LMS Course Progress"] = {
//     "filters": [
       
//         {
//             fieldname: "courses",
//             label: __("Courses"),
//             fieldtype: "MultiSelectList",
//             get_data: function(txt) {
//                 return frappe.db.get_link_options("LMS Course", txt);
//             }
//         },
//         {
//             fieldname: "status",
//             label: __("Status"),
//             fieldtype: "Select",
//             options: ["Active","Inactive","Suspended","Resigned","Left"],
//             default: ["Active"]
//         },
//         {
//             fieldname: "custom_enrollment",
//             label: __("Enrollment"),
//             fieldtype: "Check",
//             default: ["1"]
//         },
//         {
//             fieldname: "upcoming",
//             label: __("Upcoming"),
//             fieldtype: "Check",
//             default: ["1"]
//         },
//          {
//             fieldname: "published",
//             label: __("Published"),
//             fieldtype: "Check",
//             default: ["1"]
//         },

//     ]
// };
