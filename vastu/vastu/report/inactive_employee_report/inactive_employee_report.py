# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe


def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	columns =  [
		{
			"fieldname": "emp_code",
			"label": "Employee Code",
			"fieldtype": "Link",
			"options": "Employee",
			"width": 120,
		},
		{
			"fieldname": "emp_name",
			"label": "Employee Name",
			"fieldtype": "Data",
			"width": 160,
		},
		{
			"fieldname": "status",
			"label": "Status",
			"fieldtype": "Data",
			"width": 90,
		},
		{
			"fieldname": "branch",
			"label": "Branch",
			"fieldtype": "Data",
			"width": 90,
		},
		{
			"fieldname": "branch_name",
			"label": "Branch Name",
			"fieldtype": "Data",
			"width": 100,
		},
		{
			"fieldname": "company",
			"label": "Company",
			"fieldtype": "Data",
			"width": 290,
		},
		{
			"fieldname": "exit_type",
			"label": "Exit Type",
			"fieldtype": "Data",
			"width": 100,
		},
		{
			"fieldname": "reason_for_leaving",
			"label": "Reason for Leaving",
			"fieldtype": "Data",
			"width": 150,
		},
	]
	
	return columns

def get_data(filter):
	report_data = []
	print("---------------------------------------------------------------------------------",report_data)
	query = """
				SELECT
					te.name as emp_code,
					te.employee_name as emp_name,
					te.status,
					te.branch,
					te.branch_name,
					te.company,
					'Resign'as exit_type,
					ter.reason_of_leaving as reason_for_leaving
				FROM `tabEmployee Resignation` ter
				left join `tabEmployee` te on  ter.employee = te.name
				WHERE te.status = 'Inactive'
				GROUP by te.name;"""
				
	print("....1111111...",query)
	data = frappe.db.sql(query, as_dict=True)
	print("...................data.....................................",data)

	query1 = """
				SELECT
					te.name as emp_code,
					te.employee_name as emp_name,
					te.status,
					te.branch,
					te.branch_name,
					te.company,
					'Termination'as exit_type
				FROM `tabEmployee Termination` tet 
				left join `tabEmployee` te on  tet.employee = te.name
				WHERE te.status = 'Inactive'
				GROUP by te.name;"""
				
	print(".....222222...",query1)
	data1 = frappe.db.sql(query1, as_dict=True)
	print(".......................data1........................",data1)

	query2 = """
				SELECT
					te.name as emp_code,
					te.employee_name as emp_name,
					te.status,
					te.branch,
					te.branch_name,
					te.company,
					'Absconding'as exit_type
				FROM `tabEmployee Absconding` tea 
				left join `tabEmployee` te on  tea.employee = te.name
				WHERE te.status = 'Inactive'
				GROUP by te.name;"""
				
	print("......3333..........",query2)
	data2 = frappe.db.sql(query2, as_dict=True)
	print("..............................data2................",data2)

	report_data = data + data1 + data2
	return report_data



	