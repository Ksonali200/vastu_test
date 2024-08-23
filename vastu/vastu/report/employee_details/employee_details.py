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
    get_data = frappe.db.sql("""SELECT employee_name, cell_number, designation, department, branch_name, state, l1_manager, l2_manager, company_email  as mail_id from `tabEmployee` where status in ('Active', 'Resigned') """, as_dict=1)
    print("llllllllllllllllllll",get_data)
    return get_data
	

def get_conditions(filters):
	conditions ='where 1=1'
	return conditions

def get_columns(filters):

	columns = [
		{
			"label": _("Employee Code"),
            "fieldname": "employee_code",
            "fieldtype": "Data",
			"width": 130
        },
        {
			"label": _("Employee Name"),
            "fieldname": "employee_name",
            "fieldtype": "Data",
			"width": 150
        },
        {
            "label": _("Contact Number"),
            "fieldname": "cell_number",
            "fieldtype": "Data",
            "width": 130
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
            "fieldtype": "Data",
			"width": 150
        },
        {
            "label": _("State"),
            "fieldname": "state",
            "fieldtype": "Link",
            "options": "state",
			"width": 100
        },
        {
			"label": _("L1 Manager"),
            "fieldname": "l1_manager",
            "fieldtype": "Link",
            "options": "User",
			"width": 150
        },
       {
			"label": _("L2 Manager"),
            "fieldname": "l2_manager",
            "fieldtype": "Link",
            "options": "User",
			"width": 150
        },
        {
            "label": _("Company Email"),
            "fieldname": "mail_id",
            "fieldtype": "Data",
            "width": 150
        },
	]
	return columns
