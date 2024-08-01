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
    
     # {'data': '{"added":[],"changed":[["workflow_state","Open","Pending With HR"]],"data_import":null,"removed":[],"row_changed":[],"updater_reference":null}', 'docname': 'HR-EMP-00047-036'}
    if get_data:
        for row in get_data:
            changed_data = json.loads(row['data'])
            for i in changed_data['changed']:
                if i[0] in field_list:
                    data.append({'employee_id':row.get('docname'), i[0]:i[2]})

    print('dddddddddd', data)

    
    return data
	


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
