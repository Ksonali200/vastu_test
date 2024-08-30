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
			"fieldtype": "Link",
			"options": "Employee",
			"width": 100,
		},
		{
			"fieldname": "emp_name",
			"label": "Employee Name",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "status",
			"label": "Status",
			"fieldtype": "Data",
			"width": 90,
		},
		{
			"fieldname": "business_vertical",
			"label": "Business Vertical",
			"options": "Business Vertical",
			"fieldtype": "Link",
			"width": 140,
		},
		{
			"fieldname": "department",
			"label": "Department",
			"options": "Department",
			"fieldtype": "Link",
			"width": 100,
		},
		{
			"fieldname": "date_of_joining",
			"label": "Date of Joining",
			"fieldtype": "Date",
			"width": 120,
		},
		{
			"fieldname": "zone",
			"label": "Zone",
			"fieldtype": "Data",
			"width": 70,
		},
		{
			"fieldname": "state",
			"label": "State",
			"fieldtype": "Data",
			"width": 130,
		},
		{
			"fieldname": "state_bifurcation",
			"label": "State Bifurcation",
			"options": "State Bifurcation",
			"fieldtype": "Link",
			"width": 140,
		},
		{
			"fieldname": "branch",
			"label": "Branch",
			"options": "Branch",
			"fieldtype": "Link",
			"width": 90,
		},
		{
			"fieldname": "company_email",
			"label": "Company Email",
			"fieldtype": "Data",
			"width": 140,
		},
		{
			"fieldname": "designation",
			"label": "Designation",
			"options": "Designation",
			"fieldtype": "Link",
			"width": 150,
		},
		{
			"fieldname": "l1_manager",
			"label": "L1 Manager",
			"options": "User",
			"fieldtype": "Link",
			"width": 150,
		},
		{
			"fieldname": "l2_manager",
			"label": "L2 Manager",
			"options": "User",
			"fieldtype": "Link",
			"width": 150,
		},
		{
			"fieldname": "hr_manager",
			"label": "HR Manager",
			"options": "User",
			"fieldtype": "Link",
			"width": 150,
		},
		{
			"fieldname": "course",
			"label": "Course",
			"options": "LMS Course",
			"fieldtype": "Link",
			"width": 150,
		},
		{
			"fieldname": "custom_start_date",
			"label": "Enrolled on",
			"fieldtype": "Datetime",
			"width": 160,
		},
		{
			"fieldname": "custom_assigned_by",
			"label": "Assigned By",
			"fieldtype": "Data",
			"width": 120,
		},
		{
			"fieldname": "custom_end_date",
			"label": "Completion date",
			"fieldtype": "Datetime",
			"width": 160,
		},
		{
			"fieldname": "progress",
			"label": "Progress %",
			"fieldtype": "Data",
			"width": 100,
		},
		{
			"fieldname": "score",
			"label": "Score in %",
			"fieldtype": "Data",
			"width": 100,
		},
		{
			"fieldname": "result",
			"label": "Result",
			"fieldtype": "Data",
			"width": 100,
		},
		
		# {
		# 	"fieldname": "",
		# 	"label": "",
		# 	"fieldtype": "Data",
		# 	"width": 150,
		# },
		# {
		# 	"fieldname": "",
		# 	"label": "",
		# 	"fieldtype": "Data",
		# 	"width": 150,
		# },
		# {
		# 	"fieldname": "",
		# 	"label": "",
		# 	"fieldtype": "Data",
		# 	"width": 150,
		# },
		# {
		# 	"fieldname": "",
		# 	"label": "",
		# 	"fieldtype": "Data",
		# 	"width": 150,
		# },
	]
	print("...........",columns)
	return columns

def get_data(filter):
	query = """
				SELECT 
					te.name  as emp_code,
					te.employee_name as emp_name,
					te.status,
					te.business_vertical,
					te.department,
					te.date_of_joining,
					te.zone,
					te.state,
					te.state_bifurcation,
					te.branch,
					te.company_email,
					te.designation,
					te.l1_manager,
					te.l2_manager,
					te.hr_manager,
					tle.course,
					tle.custom_start_date,
					tle.custom_assigned_by,
					tle.custom_end_date,
					tle.progress
				FROM `tabLMS Enrollment` tle
				left join tabEmployee te on te.user_id = tle.`member`"""

	print(".....dddd...",query)
	data = frappe.db.sql(query, as_dict=True)
	print("....0000000000000",data)
	return data	

