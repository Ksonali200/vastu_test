# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe


# def execute(filters=None):
# 	columns, data = [], []
# 	return columns, data

def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	return columns, data

def get_columns():
	return =  [
		{
			"fieldname": "employee",
			"label": "Employee",
			"fieldtype": "Link",
			"options": "Employee",
			"width": 150,
		},
	]
	

def get_data(filters):
	data = []

		emp_list = frappe.get_all("Employee")
		for i in emp_list:
			emp_doc = frappe.get_doc("Employee",i.name)
			
	# temp[
	# 		"aaaaaa"
	# 	]
	# data.append(temp)	
	# return data	
		
			