# Copyright (c) 2025, Indictarns and contributors
# For license information, please see license.txt

# import frappe


# def execute(filters=None):
# 	columns, data = [], []
# 	return columns, data

import frappe

def execute(filters=None):
    columns = get_columns()
    data = get_data()
    return columns, data

def get_columns():
    return [
        {"label": "ID", "fieldname": "name", "fieldtype": "Link", "options": "Employee", "width": 100},
        {"label": "Full Name", "fieldname": "employee_name", "fieldtype": "Data", "width": 150},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 100},
        {"label": "Department", "fieldname": "department", "fieldtype": "Data", "width": 130},
        {"label": "Designation", "fieldname": "designation", "fieldtype": "Data", "width": 130},
        {"label": "Abbreviates", "fieldname": "abbreviates", "fieldtype": "Data", "width": 100},
        {"label": "Group Date of Joining", "fieldname": "date_of_joining", "fieldtype": "Date", "width": 120},
        {"label": "Entity Date of Transfer", "fieldname": "entity_date_of_joining", "fieldtype": "Date", "width": 120},
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 150},
        {"label": "Business Vertical", "fieldname": "business_vertical", "fieldtype": "Data", "width": 120},
        {"label": "Zone", "fieldname": "zone", "fieldtype": "Data", "width": 100},
        {"label": "State", "fieldname": "state", "fieldtype": "Data", "width": 100},
        {"label": "State Bifurcation", "fieldname": "state_bifurcation", "fieldtype": "Data", "width": 120},
        {"label": "City", "fieldname": "city", "fieldtype": "Data", "width": 100},
        {"label": "Branch Code", "fieldname": "branch", "fieldtype": "Link", "options": "Branch", "width": 120},
        {"label": "Branch Name", "fieldname": "branch_name", "fieldtype": "Data", "width": 150},
        {"label": "Business Branch", "fieldname": "custom_business_branch", "fieldtype": "Data", "width": 150},
        {"label": "L1 Manager Code", "fieldname": "reports_to", "fieldtype": "Link", "options": "Employee", "width": 120},
        {"label": "L1 Manager Name", "fieldname": "reports_to_name", "fieldtype": "Data", "width": 150},
        {"label": "L1 Manager Email", "fieldname": "l1_manager", "fieldtype": "Link", "options": "User", "width": 150},
        {"label": "L2 Manager Code", "fieldname": "custom_l2_manager_code", "fieldtype": "Data", "width": 120},
        {"label": "L2 Manager Name", "fieldname": "l2_manager_name", "fieldtype": "Data", "width": 150},
        {"label": "L2 Manager", "fieldname": "l2_manager", "fieldtype": "Link", "options": "User", "width": 120},
        {"label": "HR Manager Code", "fieldname": "custom_hr_manager_code", "fieldtype": "Data", "width": 130},
        {"label": "HR Manager Name", "fieldname": "hr_manager_name", "fieldtype": "Data", "width": 150},
        {"label": "HR Manager", "fieldname": "hr_manager", "fieldtype": "Link", "options": "User", "width": 120},
        {"label": "Relieving Date", "fieldname": "relieving_date", "fieldtype": "Date", "width": 120},
        {"label": "Name as per Aadhar", "fieldname": "name_as_per_aadhar", "fieldtype": "Data", "width": 150},
        {"label": "Mobile", "fieldname": "cell_number", "fieldtype": "Data", "width": 120},
        {"label": "Company Email", "fieldname": "company_email", "fieldtype": "Data", "width": 180},
    ]

def get_data():
    return frappe.db.sql("""
        SELECT 
            e.name, e.employee_name, e.status, e.department, e.designation, 
            e.abbreviates, e.date_of_joining, e.entity_date_of_joining, e.company, 
            e.business_vertical, e.zone, e.state, e.state_bifurcation, e.city, 
            e.branch, e.branch_name, b.custom_business_branch, 
            e.l1_manager, e.reports_to_name AS reports_to_name, e.reports_to, 
            e.custom_l2_manager_code, e.l2_manager_name, e.l2_manager, 
            e.company_email, e.custom_hr_manager_code, e.hr_manager_name, e.hr_manager, 
            e.relieving_date, e.name_as_per_aadhar, e.cell_number
        FROM `tabEmployee` e
        LEFT JOIN `tabBranch` b ON b.name = e.branch
        LEFT JOIN `tabEmployee` l1 ON l1.name = e.l1_manager
        ORDER BY e.name
    """, as_dict=True)
