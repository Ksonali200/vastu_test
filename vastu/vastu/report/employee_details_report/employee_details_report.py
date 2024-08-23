# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe


def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns(filters):

	columns = [
		{
			"label": _("Employee Code"),
            "fieldname": "employee_code",
            "fieldtype": "Data",
			"width": 130
        },
        # {
		# 	"label": _("Employee Name"),
        #     "fieldname": "employee_name",
        #     "fieldtype": "Data",
		# 	"width": 150
        # },
        # {
        #     "label": _("Contact Number"),
        #     "fieldname": "cell_number",
        #     "fieldtype": "Data",
        #     "width": 130
        # },
        # {
        #     "label": _("Designation"),
        #     "fieldname": "designation",
        #     "fieldtype": "Link",
        #     "options": "Designation",
		# 	"width": 150
        # },
        # {
        #     "label": _("Department"),
        #     "fieldname": "department",
        #     "fieldtype": "Link",
        #     "options": "Department",
		# 	"width": 150
        # },
        # {
        #     "label": _("Branch Name"),
        #     "fieldname": "branch_name",
        #     "fieldtype": "Data",
		# 	"width": 150
        # },
        # {
        #     "label": _("State"),
        #     "fieldname": "state",
        #     "fieldtype": "Link",
        #     "options": "state",
		# 	"width": 150
        # },
        # {
		# 	"label": _("L1 Manager"),
        #     "fieldname": "l1_manager",
        #     "fieldtype": "Link",
		# 	"width": 150
        # },
        # {
		# 	"label": _("L2 Manager"),
        #     "fieldname": "l2_manager",
        #     "fieldtype": "Link",
		# 	"width": 150
        # },
        # {
        #     "label": _("Company Email"),
        #     "fieldname": "company_email",
        #     "fieldtype": "Data",
        #     "width": 150
        # },
	]
	return columns

	
def get_data(filters):
	data = []

	
	query = """
			SELECT 
				"""

	data = frappe.db.sql(query, as_dict=True)
	print("....................",data)