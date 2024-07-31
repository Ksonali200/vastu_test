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
    conditions = get_conditions(filters)
    get_data = frappe.db.sql("""SELECT employee_name, cell_number, designation, department, branch_name, state, company_email as mail_id from `tabEmployee` where status in ('Active', 'Resigned') """, as_dict=1)
    print(get_data)
    return get_data
	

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
