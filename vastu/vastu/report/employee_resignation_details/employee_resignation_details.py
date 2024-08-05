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

    field_list = ['name','creation', 'modified', 'modified_by', 'owner', 'workflow_state', 'employee', 'first_name', 'last_name','employee_name', 'company_email', 'personal_email', 'cell_number', 'current_address', 'permanent_address', 'resignation_date', 'expected_relieving_date', 'reason_of_leaving', 'reason_of_separation', 'approved_relieving_date','future_hire', 'resignation_type', 'documents', 'resignee_comment', 'declaration', 'company', 'hold_salary', 
        'exit_manager', 'functional_head', 'recover_days', 'waive_off', 'user_id', 'l1_manager', 'l1_manager_name','l2_manager', 'l2_manager_name', 'exit_manager_name', 'hr_manager', 'hr_manager_name', 'date_of_joining', 'notice_period','date_of_joining']                  

    
    data = []

    employee_resignation = frappe.db.sql("""SELECT * from `tabEmployee Resignation` """, as_dict=1)

    employee_resignation_name_list = [item.name for item in employee_resignation] 

    if len(employee_resignation_name_list) == 0:
        pass
    elif len(employee_resignation_name_list) == 1:
        get_version_data = frappe.db.sql("""SELECT docname,time(creation) as modification_time,creation as modified, name, owner, data from `tabVersion` where docname = '{0}'""".format(employee_resignation_name_list[0]), as_dict=1)
    elif len(employee_resignation_name_list) > 1:
        get_version_data = frappe.db.sql("""SELECT docname, creation  as modified, name, owner, data from `tabVersion` where docname in {0}""".format(tuple(employee_resignation_name_list)), as_dict=1)

    new_list = []
    if get_version_data:
        for row in get_version_data:
            changed_data = json.loads(row['data'])
            for item in changed_data['changed']:
                if item[0] in field_list:
                    employee = frappe.get_value('Employee Resignation', {'name':row.get('docname')}, 'employee')
                    employee_name = frappe.get_value('Employee Resignation', {'name':row.get('docname')}, 'employee_name')
                    workflow_state = frappe.get_value('Employee Resignation', {'name':row.get('docname')}, 'workflow_state')
                    print('***********************', item[0])
                    new_list.append({'name':row.get('docname'),'old_'+item[0]:item[1] ,item[0]:item[2], 'modified':row.get('modified'), 'modified_by':row.get('owner'),'employee':employee,'employee_name':employee_name, 'workflow_state':workflow_state,'modification_time':row.get('modification_time')})

    print('nnnnnnnnnnnnn', new_list)

    for i in new_list:
        employee_resignation.append(i)


    for row in employee_resignation:
        if row.get('modified_by') != None:
            get_modified_by_id = frappe.get_value("Employee", {'user_id':row.get('modified_by')}, 'name')
            designation = frappe.get_value("Employee", {'user_id':row.get('modified_by')}, 'designation')
        else:
            created_by = frappe.get_value("Employee", {'user_id':row.get('modified_by')}, 'name')
            designation = frappe.get_value("Employee", {'user_id':row.get('owner')}, 'designation')
    
    return employee_resignation
	


def get_conditions(filters):
	conditions ='where 1=1'
	return conditions

def get_columns(filters):

	columns = [
        {
            "label": _("ID"),
            "fieldname": "name",
            "fieldtype": "Link",
            "options":"Employee",
            "width": 100
        },
        {
            "label": _("Employee ID"),
            "fieldname": "employee",
            "fieldtype": "Link",
            "options":"Employee",
            "width": 100
        },
        {
            "label": _("Employee Name"),
            "fieldname": "employee_name",
            "fieldtype": "data",
            "width": 100
        },
        {
            "label": _("Date of Joining"),
            "fieldname": "old_date_of_joining",
            "fieldtype": "Date",
            "width": 100
        },
        {
            "label": _("Changed Date of Joining"),
            "fieldname": "date_of_joining",
            "fieldtype": "Date",
            "width": 100
        },
        {
            "label": _("Notice Period"),
            "fieldname": "old_notice_period",
            "fieldtype": "data",
            "width": 100
        },
        {
            "label": _("Changed Notice Period"),
            "fieldname": "notice_period",
            "fieldtype": "data",
            "width": 100
        },
        {
            "label": _("Status"),
            "fieldname": "old_workflow_state",
            "fieldtype": "data",
            "width": 100
        },
        {
            "label": _("Changed Status"),
            "fieldname": "workflow_state",
            "fieldtype": "data",
            "width": 100
        },
        {
            "label": _("Created by"),
            "fieldname": "owner",
            "fieldtype": "data",
            "width": 100
        },
        {
            "label": _("Action Date"),
            "fieldname": "modified",
            "fieldtype": "data",
            "width": 100
        },
        {
            "label": _("Modified by"),
            "fieldname": "modified_by",
            "fieldtype": "data",
            "width": 100
        },
        {
            "label": _("Role"),
            "fieldname": "designation",
            "fieldtype": "Data",
			"width": 100
        },
        {
            "label": _("Resignation Date"),
            "fieldname": "old_resignation_date",
            "fieldtype": "Data",
            "width": 100
        },
        {
            "label": _("Changed Resignation Date"),
            "fieldname": "resignation_date",
            "fieldtype": "Data",
			"width": 100
        },
         {
            "label": _("Recover Days"),
            "fieldname": "old_recover_days",
            "fieldtype": "Data",
            "width": 100
        },
        {
            "label": _("Changed Recover Days"),
            "fieldname": "recover_days",
            "fieldtype": "Data",
            "width": 100
        },
         {
            "label": _("Expected Relieving Date"),
            "fieldname": "old_expected_relieving_date",
            "fieldtype": "Date",
            "width": 100
        },
        {
            "label": _("Changed Expected Relieving Date"),
            "fieldname": "expected_relieving_date",
            "fieldtype": "Date",
            "width": 100
        },
        {
            "label": _("Approved Relieving Date"),
            "fieldname": "old_approved_relieving_date",
            "fieldtype": "data",
            "width": 100
        },
        {
            "label": _("Changed Approved Relieving Date"),
            "fieldname": "approved_relieving_date",
            "fieldtype": "data",
			"width": 100
        },
        {
            "label": _("Resignation Type"),
            "fieldname": "old_resignation_type",
            "fieldtype": "Data",
            "width": 100
        },
        {
            "label": _("Changed Resignation Type"),
            "fieldname": "resignation_type",
            "fieldtype": "Data",
			"width": 100
        },
        {
            "label": _("Reason for Separation"),
            "fieldname": "old_reason_of_separation",
            "fieldtype": "Data",
            "width": 100
        },
        {
            "label": _("Changed Reason for Separation"),
            "fieldname": "reason_of_separation",
            "fieldtype": "Data",
            "width": 100
        },
        {
            "label": _("Comment"),
            "fieldname": "resignee_comment",
            "fieldtype": "Data",
            "width": 100
        },
        {
            "label": _("Hold Salary"),
            "fieldname": "old_hold_salary",
            "fieldtype": "Data",
            "width": 100
        },
        {
            "label": _("Changed Hold Salary"),
            "fieldname": "hold_salary",
            "fieldtype": "Data",
            "width": 100
        },
        {
            "label": _("Changed Attachment"),
            "fieldname": "documents",
            "fieldtype": "Attach",
            "width": 100
        },
        # {
        #     "label": _("Attachment CRIF"),
        #     "fieldname": "mail_id",
        #     "fieldtype": "data",
        #     "width": 100
        # },
	]
	return columns
