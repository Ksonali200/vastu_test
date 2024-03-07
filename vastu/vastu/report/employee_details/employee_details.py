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
		query = """	SELECT employee_name,designation,department
			FROM tabEmployee %s """%conditions
		print("------query-----------------",query)
		return frappe.db.sql(query,debug =1)

	except Exception as e:
		raise frappe.log_error(e)

def get_conditions(filters):
	conditions ='where 1=1'
	return conditions

def get_columns(filters):

	columns = [
		{
			"label": _("Employee Name"),
            "fieldname": "employee_name",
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
            "fieldname": "designation",
            "fieldtype": "Link",
            "options": "Department",
			"width": 150
        },
		
	]
	return columns
