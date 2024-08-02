# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe import _
import json


def execute(filters=None):
	columns, data = [], []
	columns = get_columns(filters)
	data = get_data(filters)
	return columns, data


def get_data(filters):
    conditions = get_conditions(filters)

    get_data = frappe.db.sql("""SELECT data, docname from `tabVersion` where ref_doctype = 'Employee Resignation' """, as_dict=1)

    field_list = ['name','creation', 'modified', 'modified_by', 'owner', 'workflow_state', 'employee', 'first_name', 'last_name',
        'employee_name', 'company_email', 'personal_email', 'cell_number', 'current_address', 'permanent_address', 
        'resignation_date', 'expected_relieving_date', 'reason_of_leaving', 'reason_of_separation', 'approved_relieving_date',
        'future_hire', 'resignation_type', 'documents', 'resignee_comment', 'declaration', 'company', 'hold_salary', 
        'exit_manager', 'functional_head', 'recover_days', 'waive_off', 'user_id', 'l1_manager', 'l1_manager_name',
        'l2_manager', 'l2_manager_name', 'exit_manager_name', 'hr_manager', 'hr_manager_name', 'date_of_joining', 'notice_period']                  

    
    data = []

    employee_resignation = frappe.db.sql("""SELECT 'name','creation', 'modified', 'modified_by', 'owner', 'workflow_state', 'employee', 'first_name', 'last_name','employee_name', 'company_email', 'personal_email', 'cell_number', 'current_address', 'permanent_address', 'resignation_date', 'expected_relieving_date', 'reason_of_leaving', 'reason_of_separation', 'approved_relieving_date',
        'future_hire', 'resignation_type', 'documents', 'resignee_comment', 'declaration', 'company', 'hold_salary','exit_manager', 'functional_head', 'recover_days', 'waive_off', 'user_id', 'l1_manager', 'l1_manager_name','l2_manager', 'l2_manager_name', 'exit_manager_name', 'hr_manager', 'hr_manager_name', 'date_of_joining', 'notice_period' from `tabEmployee Resignation` """, as_dict=1)
    
    if get_data:
        for row in get_data:
            changed_data = json.loads(row['data'])
            for i in changed_data['changed']:
                if i[0] in field_list:
                    data.append({'employee_id':row.get('docname'), i[0]:i[2]})

    for row in employee_resignation:
        for row1 in data:
            if row.get('employee') == row1.get('employee_id'):
                row.update(row1)
            else:
                pass

    print('dddddddddd', data)

    
    return employee_resignation
	


def get_conditions(filters):
	conditions ='where 1=1'
	return conditions

def get_columns(filters):

	columns = [
        {
            "label": _("Employee Name"),
            "fieldname": "name",
            "fieldtype": "Link",
            "options":"Employee",
            "width": 150
        },
		{
			"label": _("Stage"),
            "fieldname": "employee_name",
            "fieldtype": "data",
			"width": 150
        },
        {
            "label": _("Status"),
            "fieldname": "cell_number",
            "fieldtype": "data",
            "width": 150
        },
        {
            "label": _("Role"),
            "fieldname": "designation",
            "fieldtype": "Link",
            "options": "Designation",
			"width": 150
        },
        {
            "label": _("Resignation Date"),
            "fieldname": "department",
            "fieldtype": "Link",
            "options": "Department",
			"width": 150
        },
        {
            "label": _("Approved Relieving Date"),
            "fieldname": "branch_name",
            "fieldtype": "data",
			"width": 150
        },
        {
            "label": _("Resignation Type"),
            "fieldname": "state",
            "fieldtype": "Link",
            "options": "state",
			"width": 150
        },
        {
            "label": _("Reason for Separation"),
            "fieldname": "mail_id",
            "fieldtype": "data",
            "width": 150
        },
        {
            "label": _("Absconding"),
            "fieldname": "mail_id",
            "fieldtype": "data",
            "width": 150
        },
        {
            "label": _("Comment"),
            "fieldname": "mail_id",
            "fieldtype": "data",
            "width": 150
        },
        {
            "label": _("Attachment"),
            "fieldname": "mail_id",
            "fieldtype": "data",
            "width": 150
        },
        {
            "label": _("Attachment CRIF"),
            "fieldname": "mail_id",
            "fieldtype": "data",
            "width": 150
        },
	]
	return columns
