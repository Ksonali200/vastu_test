// Copyright (c) 2025, Indictarns and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Users Details Report"] = {
	"filters": [
		{
			"fieldname": "user_id",
			"label": "User ID",
			"fieldtype": "Link",
			"options": "User",
		},
		{
			"fieldname": "status",
			"label": "Status",
			"fieldtype": "Select",
			"options": "\nActive\nInactive"
		},
		{
			"fieldname": "employee_id",
			"label": "Employee ID",
			"fieldtype": "Link",
			"options": "Employee",
		},
	]
};
