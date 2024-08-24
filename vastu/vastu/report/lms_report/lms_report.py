# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe


# def execute(filters=None):
# 	columns, data = [], []
# 	columns = get_columns()
# 	data = get_data(filters)
# 	return columns, data


# def get_columns():
# 	print("........1111")
# 	columns =  [
# 		{
# 			"fieldname": "course",
# 			"label": "Course",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 	]
# 	print("...........",columns)
# 	return columns




# def get_data(filters):
# 	print("....2222")
# 	data = []

# 		query = """
# 					SELECT 
# 						tle.course 
# 					FROM `tabLMS Enrollment` tle  """

# 		print(".....dddd...",query)
# 	data = frappe.db.sql(query, as_dict=True)
# 	return data
# 	print("...vvv",data)