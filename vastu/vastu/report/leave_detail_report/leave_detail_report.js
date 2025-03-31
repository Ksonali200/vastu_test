// Copyright (c) 2025, Indictarns and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Leave Detail Report"] = {
	"filters": [
				{
			"fieldname": "employee_id",
			"label": "Employee ID",
			"fieldtype": "Link",
			"options": "Employee",
		},
		{
			"fieldname": "start_date",
			"label": "Start Date",
			"fieldtype": "Date",
			"default": frappe.datetime.get_today().substring(0, 4) + "-01-01"
			// "default": datetime(datetime.today().year, 1, 1).strftime('%Y-%m-%d')
		},
		{
			"fieldname": "end_date",
			"label": "End Date",
			"fieldtype": "Date",
			"default": frappe.datetime.get_today(),
		},
		{
			"fieldname": "status",
			"label": "Status",
			"fieldtype": "Select",
			"options": "\nActive\nInactive\nSuspended\nResigned\nLeft"
		},
		{
			"fieldname": "company",
			"label": "Company",
			"fieldtype": "Link",
			"options": "Company"
		},
		{
			"fieldname": "include_31_dec",
			"label": "Include Carry Forwarded as on 31st Dec",
			"fieldtype": "Check",
		},
	]
};
