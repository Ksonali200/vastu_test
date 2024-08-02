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

    employee_resignation = frappe.db.sql("""SELECT * from `tabEmployee Resignation` """, as_dict=1)

    employee_resignation_name_list = [item.name for item in employee_resignation] 

    if len(employee_resignation_name_list) == 0:
        pass
    elif len(employee_resignation_name_list) == 1:
        get_version_data = frappe.db.sql("""SELECT date(creation) as modified, name, owner, data from `tabVersion` where docname = '{0}'""".format(employee_resignation_name_list[0]), as_dict=1)
    elif len(employee_resignation_name_list) > 1:
        get_version_data = frappe.db.sql("""SELECT date(creation) as modified, name, owner, data from `tabVersion` where docname in {0}""".format(tuple(employee_resignation_name_list)), as_dict=1)

    #print('ddddddddddddddddd', get_version_data)

    new_list = []
    if get_version_data:
        for row in get_version_data:
            changed_data = json.loads(row['data'])
            print('ccccccccccccccc', changed_data)
            for item in changed_data:
                print('iiitem', item)
                for i in item:
                    print('ffffffffffffffffffffff', )
                    new_list.append({i[0]:i[2], })


    print('new_dict', new_dict)

    for row in employee_resignation:
        if row.get('modified_by') != None:
            designation = frappe.get_value("Employee", {'user_id':row.get('modified_by')}, 'designation')
            print('d111', designation)
        else:
            designation = frappe.get_value("Employee", {'user_id':row.get('owner')}, 'designation')
            print('d22', designation)

    # print('dddddddddd', employee_resignation)

    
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
            "width": 150
        },
        {
            "label": _("Employee Name"),
            "fieldname": "employee",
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
            "label": _("Status"),
            "fieldname": "workflow_state",
            "fieldtype": "data",
            "width": 150
        },
        {
            "label": _("Role"),
            "fieldname": "designation",
            "fieldtype": "Data",
			"width": 150
        },
        {
            "label": _("Resignation Date"),
            "fieldname": "creation",
            "fieldtype": "Data",
			"width": 150
        },
        {
            "label": _("Approved Relieving Date"),
            "fieldname": "approved_relieving_date",
            "fieldtype": "data",
			"width": 150
        },
        {
            "label": _("Resignation Type"),
            "fieldname": "resignation_type",
            "fieldtype": "Data",
			"width": 150
        },
        {
            "label": _("Reason for Separation"),
            "fieldname": "reason_of_separation",
            "fieldtype": "Data",
            "width": 150
        },
        {
            "label": _("Comment"),
            "fieldname": "resignee_comment",
            "fieldtype": "Data",
            "width": 150
        },
        {
            "label": _("Attachment"),
            "fieldname": "documents",
            "fieldtype": "Attach",
            "width": 150
        },
        # {
        #     "label": _("Attachment CRIF"),
        #     "fieldname": "mail_id",
        #     "fieldtype": "data",
        #     "width": 150
        # },
	]
	return columns
