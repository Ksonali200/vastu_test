# Copyright (c) 2025, Indictarns and contributors
# For license information, please see license.txt

# import frappe


# def execute(filters=None):
# 	columns, data = [], []
# 	return columns, data

import frappe

from bs4 import BeautifulSoup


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
			"width": 240,
		},
		{
			"fieldname": "user_name",
			"label": "User Name",
			"fieldtype": "Link",
			"options": "User",
			"width": 130,
		},
		{
			"fieldname": "employee_id",
			"label": "Employee ID",
			"fieldtype": "Link",
			"options": "Employee",
			"width": 120,
		},
		{
			"fieldname": "creation_date",
			"label": "Creation date",
			"fieldtype": "Datetime",
			"width": 160,
		},
		
		{
			"fieldname": "disable_date",
			"label": "Disable Date",
			"fieldtype": "Datetime",
			"width": 160,
		},
		{
			"fieldname": "last_login_date",
			"label": "Last Login Date",
			"fieldtype": "Datetime",
			"width": 160,
		},
		{
			"fieldname": "status",
			"label": "Status",
			"fieldtype": "Data",
			"width": 100,
		},
		{
			"fieldname": "current_roles",
			"label": "Current Roles",
			"fieldtype": "Small Text",
			"width": 400,
		},
	]
	
	return columns

def get_data(filters):
	conditions = ""

	if filters.get("user_id"):
		conditions += " AND tu.name = '{0}'".format(filters.get("user_id"))

	if filters.get("status"):
		if filters.get('status') == 'Active':
			conditions += " AND tu.enabled = 1"

		if filters.get('status') == 'Inactive':
			conditions += " AND tu.enabled = 0"
	
	if filters.get("employee_id"):
		conditions += " AND te.name = '{0}'".format(filters.get("employee_id"))
	

	query = """
				SELECT 
					tu.name  as user_id,
					tu.full_name as user_name,
					te.name as employee_id,
					te.creation as creation_date,
					CASE 
						WHEN tu.enabled = 0 THEN tu.modified 
						ELSE NULL 
					END AS disable_date,
					tu.last_active as last_login_date,
					CASE 
						WHEN tu.enabled = 1 THEN 'Active'
						WHEN tu.enabled = 0 THEN 'Inactive'
					END AS status
					FROM `tabUser` tu
					left join `tabEmployee` te on te.user_id = tu.name
					where 1=1 {0}
					""".format(conditions)
	data1 = frappe.db.sql(query, as_dict=True)
	for i in data1:
		roles = frappe.get_roles(i.get('user_id'))
		roles_string = " , ".join(roles)
		i['current_roles'] = roles_string

	
	return data1
