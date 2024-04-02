# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.query_builder.functions import Count, Extract, Sum
from frappe.utils import cint, cstr, getdate
from calendar import monthrange
from datetime import datetime


def execute(filters=None):
	columns, data = [], []
	columns = get_columns(filters)
	data = get_data(filters)
	return columns, data


def get_data(filters):
	try:
		conditions = get_conditions(filters)
		query = """	SELECT name,employee_name,designation,department,final_confirmation_date,
			reports_to_name,l2_manager_name,hr_manager_name""
			FROM tabEmployee %s """%conditions
		return frappe.db.sql(query,debug =1)

	except Exception as e:
		raise frappe.log_error(e)

def get_conditions(filters):
	conditions ="where confirmation_status != 'Confirmed'"

	if filters.get('employee'):
		condt = """ and name ='%s'"""%filters.get('employee')
		conditions = conditions + condt

	if filters.get('company'):
		condt = """ and company ='%s'"""%filters.get('company')
		conditions = conditions + condt
	
	if filters.get('month') and filters.get('year'):
		month = int(filters.get('month'))
		year = int(filters.get('year'))
		start_date,end_date = get_range(month,year)
		condt = """ and final_confirmation_date BETWEEN '{0}' and '{1}' """.format(start_date,end_date)
		conditions = conditions + condt

	if "HR Head" in frappe.get_roles(frappe.session.user):
		pass
	elif "HR Manager" in frappe.get_roles(frappe.session.user):
		employee_id = frappe.db.get_value("Employee",{'user_id':frappe.session.user},"name")
		if employee_id:
			condt = """ and hr_manager ='%s'"""%employee_id
			conditions = conditions + condt
	elif "L1 Manager" in frappe.get_roles(frappe.session.user):
		employee_id = frappe.db.get_value("Employee",{'user_id':frappe.session.user},"name")
		if employee_id:
			condt = """ and reports_to ='%s'"""%employee_id
			conditions = conditions + condt

	return conditions

def get_columns(filters):

	columns = [
	   	
	   	{
            "label": _("ID"),
            "fieldname": "Employee",
            "fieldtype": "Link",
            "options": "Employee",
			"width": 150
        },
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
        {
            "label": _("Confirmation Date"),
            "fieldname": "final_confirmation_date",
            "fieldtype": "Date",
			"width": 150
        },
        {
            "label": _("L1 Manager"),
            "fieldname": "reports_to",
            "fieldtype": "Link",
            "options": "Employee",
			"width": 150
        },
        {
            "label": _("L2 Manager"),
            "fieldname": "l2_manager",
            "fieldtype": "Link",
            "options": "Employee",
			"width": 150
        },
        {
            "label": _("HR Manager"),
            "fieldname": "hr_manager",
            "fieldtype": "Link",
            "options": "Employee",
			"width": 150
        },
	]
	return columns

@frappe.whitelist()
def get_confirmation_years():
	"""Returns all the years for which Employee records exist"""
	Employee = frappe.qb.DocType("Employee")
	year_list = (
		frappe.qb.from_(Employee)
		.select(Extract("year", Employee.final_confirmation_date).as_("year"))
		.distinct()
	).run(as_dict=True)

	if year_list:
		year_list = [ year for year in year_list if year.get('year') is not None ]
		year_list.sort(key=lambda d: d.year, reverse=True)
	else:
		year_list = [frappe._dict({"year": getdate().year})]

	return "\n".join(cstr(entry.year) for entry in year_list)

def get_range(month, year):
	if month == 0:
		start_date = datetime(year, 1, 1).date()
		end_date = datetime(year, 12, 31).date()
		return start_date,end_date
	else:	
		start_date = datetime(year, month, 1).date()
		last_day_of_month = monthrange(year, month)[1]
		end_date = datetime(year, month, last_day_of_month).date()
	return start_date,end_date