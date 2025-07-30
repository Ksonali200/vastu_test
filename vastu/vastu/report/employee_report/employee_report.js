// Copyright (c) 2025, Indictarns and contributors
// For license information, please see license.txt
/* eslint-disable */

// frappe.query_reports["Employee Report"] = {
// 	"filters": [

// 	]
// };


frappe.query_reports["Employee Report"] = {
    "filters": [
        {
            "fieldname": "employee_id",
            "label": "Employee ID",
            "fieldtype": "Link",
            "options": "Employee"
        },
        {
            "fieldname": "full_name",
            "label": "Full Name",
            "fieldtype": "Data"
        },
        {
            "fieldname": "department",
            "label": "Department",
            "fieldtype": "Link",
            "options": "Department"
        },
        {
            "fieldname": "designation",
            "label": "Designation",
            "fieldtype": "Link",
            "options": "Designation"
        },
        {
            "fieldname": "status",
            "label": "Status",
            "fieldtype": "Select",
            "options": ["", "Active", "Left", "Suspended", "Resign"]
        },
        {
            "fieldname": "branch",
            "label": "Branch Code",
            "fieldtype": "Link",
            "options": "Branch"
        }
    ]
};
