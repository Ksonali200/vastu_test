# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe


def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	print("........1111")
	columns =  [
		{
			"fieldname": "emp_code",
			"label": "Employee Code",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "emp_name",
			"label": "Employee Name",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "course",
			"label": "Course",
			"fieldtype": "Data",
			"width": 150,
		},
		
	]
	print("...........",columns)
	return columns

def get_data(filter):
	query = """
				SELECT 
					te.name  as emp_code,
					tle.course,
					te.employee_name as emp_name
				FROM `tabLMS Enrollment` tle
				left join tabEmployee te on te.user_id = tle.`member`"""

	print(".....dddd...",query)
	data = frappe.db.sql(query, as_dict=True)
	print("....0000000000000",data)
	return data	

