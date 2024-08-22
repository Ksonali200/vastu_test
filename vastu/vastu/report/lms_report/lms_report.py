# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe




def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	return columns, data

# def get_columns():
# 	return =  [
# 		{
# 			"fieldname": "emp_code",
# 			"label": "Employee Code",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "member_name",
# 			"label": "Employee",
# 			"fieldtype": "Data",
# 			# "options": "Employee",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "Status",
# 			"label": "status",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "Business Vertical",
# 			"label": " ",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "Department",
# 			"label": "department",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "Date of Joining",
# 			"label": "date_of_joining",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "Zone",
# 			"label": "zone",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "State",
# 			"label": "state",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "State Bifurcation",
# 			"label": "state_bifurcation",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "Branch",
# 			"label": "branch",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "Company Email",
# 			"label": "company_email",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "Designation ",
# 			"label": "designation",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "L1 Manager",
# 			"label": "l1_manager",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "L2 Manager",
# 			"label": "l2_manager",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "HR Manager",
# 			"label": "hr_manager",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "Course ID",
# 			"label": "course_id",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "Enrolled on (Date )",
# 			"label": "enrolled_on",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "Assigned Source",
# 			"label": "assigned_source",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "Assigned By",
# 			"label": "assigned_by",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		{
# 			"fieldname": "Course Name",
# 			"label": "course_name",
# 			"fieldtype": "Data",
# 			"width": 150,
# 		},
# 		# {
# 		# 	"fieldname": " ",
# 		# 	"label": " ",
# 		# 	"fieldtype": "Data",
# 		# 	"width": 150,
# 		# },

# 	]
	

# def get_data(filters):
# 	data = []

# 		query = """
# 					SELECT 
# 						tle.member_name
# 						From `tabLMS Enrollment` tle """

# 		print(".....dddd...",query)
# 	data = frappe.db.sql(query, as_dict=True)
# 	return data
# 	print("...vvv",data)

	
		
			