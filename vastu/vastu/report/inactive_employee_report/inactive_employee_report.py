# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import formatdate


def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)

	for row in data:
		print(".....",row)
		if 'resignation_date' in row:
			row['resignation_date'] = formatdate(row['resignation_date'], "dd-MM-yyyy") if row['resignation_date'] else ''
		row['reliving_date'] = formatdate(row['reliving_date'], "dd-MM-yyyy")
		row['date_of_joining'] = formatdate(row['date_of_joining'], "dd-MM-yyyy")
		row['entity_date_of_joining'] = formatdate(row['entity_date_of_joining'], "dd-MM-yyyy")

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
			"fieldname": "date_of_joining",
			"label": "Group Date of Joining",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "entity_date_of_joining",
			"label": "Entity Date of Joining",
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
			"fieldname": "department",
			"label": "Department",
			"fieldtype": "Data",
			"width": 130,
		},
		{
			"fieldname": "designation",
			"label": "Designation",
			"fieldtype": "Data",
			"width": 130,
		},
		{
			"fieldname": "business_vertical",
			"label": "Business Vertical",
			"fieldtype": "Data",
			"width": 130,
		},
		{
			"fieldname": "state",
			"label": "State",
			"fieldtype": "Data",
			"width": 130,
		},
		{
			"fieldname": "notice_number_of_days",
			"label": "Notice (days)",
			"fieldtype": "Data",
			"width": 110,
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
			"fieldname": "workflow_state",
			"label": "workflow State",
			"fieldtype": "Data",
			"width": 130,
		},
		{
			"fieldname": "reason_for_leaving",
			"label": "Reason for Leaving",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "reliving_date",
			"label": "Reliving Date",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "reason_of_separation",
			"label": "Reason of Separation",
			"fieldtype": "Data",
			"width": 160,
		},
		{
			"fieldname": "resignation_date",
			"label": "Resignation Date",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "future_hire",
			"label": "Future Hire",
			"fieldtype": "Data",
			"width": 100,
		},
		{
			"fieldname": "waive_off",
			"label": "Notice Period Waive off",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "recover_days",
			"label": "Recover Days",
			"fieldtype": "Data",
			"width": 150,
		},
		
	]
	
	return columns

def get_data(filter):
	report_data = []
	# print("---------------------------------------------------------------------------------",report_data)
	query = """
				SELECT
					te.name as emp_code,
					te.employee_name as emp_name,
					te.date_of_joining as date_of_joining,
					te.entity_date_of_joining as entity_date_of_joining,
					te.status,
					te.branch,
					te.branch_name,
					te.department,
					te.designation,
					te.business_vertical,
					te.state,
					te.notice_number_of_days,
					te.company,
					'Resign'as exit_type,
					ter.workflow_state as workflow_state,
					ter.reason_of_leaving as reason_for_leaving,
					ter.approved_relieving_date as reliving_date,
					ter.reason_of_separation as reason_of_separation,
					ter.resignation_date as resignation_date,
					ter.future_hire as future_hire,
					ter.waive_off as waive_off,
					ter.recover_days as recover_days
				FROM `tabEmployee Resignation` ter
				left join `tabEmployee` te on  ter.employee = te.name
				WHERE te.status = 'Inactive' and ter.docstatus = 1
				GROUP by te.name;"""
				
	print("....1111111...",query)
	data = frappe.db.sql(query, as_dict=True)
	# print("...................data.....................................",data)

	query1 = """
				SELECT
					te.name as emp_code,
					te.employee_name as emp_name,
					te.date_of_joining as date_of_joining,
					te.entity_date_of_joining as entity_date_of_joining,
					te.status,
					te.branch,
					te.branch_name,
					te.department,
					te.designation,
					te.business_vertical,
					te.state,
					te.notice_number_of_days,
					te.company,
					'Termination'as exit_type,
					CASE 
						WHEN tet.docstatus = 1 THEN 'Submitted'
					END AS workflow_state,
					tet.termination_date as reliving_date
				FROM `tabEmployee Termination` tet 
				left join `tabEmployee` te on  tet.employee = te.name
				WHERE te.status = 'Inactive' and tet.docstatus = 1
				GROUP by te.name;"""
				
	print(".....222222...",query1)
	data1 = frappe.db.sql(query1, as_dict=True)
	print(".......................data1........................",data1)

	query2 = """
				SELECT
					te.name as emp_code,
					te.employee_name as emp_name,
					te.date_of_joining as date_of_joining,
					te.entity_date_of_joining as entity_date_of_joining,
					te.status,
					te.branch,
					te.branch_name,
					te.department,
					te.designation,
					te.business_vertical,
					te.state,
					te.notice_number_of_days,
					te.company,
					'Absconding'as exit_type,
					tea.workflow_state as workflow_state,
					tea.absconding_date as reliving_date
				FROM `tabEmployee Absconding` tea 
				left join `tabEmployee` te on  tea.employee = te.name
				WHERE te.status = 'Inactive' and tea.docstatus = 1
				GROUP by te.name;"""
				
	print("......3333..........",query2)
	data2 = frappe.db.sql(query2, as_dict=True)
	print("..............................data2................",data2)

	report_data = data + data1 + data2
	return report_data



	


