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
    sql_query_1 = """SELECT name as employee_code, employee_name, cell_number, designation, department, branch_name, state, l1_manager, l2_manager, company_email  as mail_id from `tabEmployee` where status in ('Active', 'Resigned') """
    sql_query_2 =  """SELECT name as employee_code, employee_name, cell_number, designation, department, branch_name, state, l1_manager, l2_manager, company_email  as mail_id from `tabEmployee` where status in ('Active', 'Resigned') AND name not in ('00001','00002','02400','02554','09842') """
    
    user = frappe.session.user
    print("..................",frappe.get_roles(user))
    if "System Manager" in frappe.get_roles(user):
        print(111111111111111111)
        get_data = frappe.db.sql(sql_query_1, as_dict=1)

    else:
        get_data = frappe.db.sql(sql_query_2, as_dict=1)
        print(222222222222222222222)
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
