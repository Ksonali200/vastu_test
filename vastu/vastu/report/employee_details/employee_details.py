# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def execute(filters=None):
	columns, data = [], []
	columns = get_columns(filters)
	data = get_data(filters)
	return columns, data

def get_data(filters):
	try:
		conditions = get_conditions(filters)
		query = """	SELECT name,employee_name,cell_number,designation,department,branch_name,state,company_email as mail_id
			FROM tabEmployee %s """%conditions
		return frappe.db.sql(query,debug =1)

	except Exception as e:
		raise frappe.log_error(e)

def get_conditions(filters):
	conditions ='where 1=1'
	return conditions

def get_columns(filters):

	columns = [
        {
            "label": _("Employee ID"),
            "fieldname": "name",
            "fieldtype": "Link",
            "options":"Employee",
            "width": 150
        },
		{
			"label": _("Employee Name"),
            "fieldname": "employee_name",
            "fieldtype": "data",
			"width": 150
        },
        {
            "label": _("Contact Number"),
            "fieldname": "cell_number",
            "fieldtype": "data",
            "width": 150
        },
        {
            "label": _("Designation"),
            "fieldname": "designation",
            "fieldtype": "Link",
            "options": "Designation",
			"width": 150
        },
        {
            "label": _("Department"),
            "fieldname": "department",
            "fieldtype": "Link",
            "options": "Department",
			"width": 150
        },
        {
            "label": _("Branch Name"),
            "fieldname": "branch_name",
            "fieldtype": "data",
			"width": 150
        },
        {
            "label": _("State"),
            "fieldname": "state",
            "fieldtype": "Link",
            "options": "state",
			"width": 150
        },
        {
            "label": _("Company Email"),
            "fieldname": "mail_id",
            "fieldtype": "data",
            "width": 150
        },
	]
	return columns
