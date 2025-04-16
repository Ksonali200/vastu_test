// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["LMS Report"] = {
	"filters": [
		// {
		// 	"fieldname": "course",
		// 	"label": __("Course"),
		// 	"fieldtype": "Link",
		// 	"options": "LMS Course"
		// },
		{
			fieldname: "course",
			label: __("Course"),
			fieldtype: "MultiSelectList",
			get_data: function (txt) {
				return frappe.db.get_link_options("LMS Course", txt);
			},
		},

	]
};
