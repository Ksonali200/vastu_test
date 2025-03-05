# Copyright (c) 2025, Indictarns and contributors
# For license information, please see license.txt

import frappe



def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	return columns, data



def get_columns():
	columns =  [
		{
			"fieldname": "user_id",
			"label": "User ID",
			"fieldtype": "Link",
			"options": "User",
			"width": 120,
		},
		{
			"fieldname": "user_name",
			"label": "User Name",
			"fieldtype": "Link",
			"options": "User",
			"width": 120,
		},
		# {
		# 	"fieldname": "employee_id",
		# 	"label": "Employee ID",
		# 	"fieldtype": "Link",
		# 	"options": "Employee",
		# 	"width": 120,
		# },
		# {
		# 	"fieldname": "creation_date",
		# 	"label": "Creation date",
		# 	"fieldtype": "Datetime",
		# 	"width": 160,
		# },
		# {
		# 	"fieldname": "last_login_date",
		# 	"label": "Last Login Date",
		# 	"fieldtype": "Datetime",
		# 	"width": 100,
		# },
		# {
		# 	"fieldname": "disable_date",
		# 	"label": "Disable Date",
		# 	"fieldtype": "Datetime",
		# 	"width": 100,
		# },
		# {
		# 	"fieldname": "status",
		# 	"label": "Status",
		# 	"fieldtype": "Data",
		# 	"width": 100,
		# },
		# {
		# 	"fieldname": "current_roles",
		# 	"label": "Current Roles",
		# 	"fieldtype": "Small Text",
		# 	"width": 100,
		# },
	]
	return columns

def get_data(filters):

	query = """
			   SELECT
			   		tu.name as user_id
			   		tu.full_name as user_name

			   FROM `tabUser` tu"""

	data = frappe.db.sql(query, as_dict=True)