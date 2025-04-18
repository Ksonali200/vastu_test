# Copyright (c) 2025, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import get_first_day, get_last_day, today, formatdate
from datetime import datetime, date
from hrms.hr.report.employee_leave_balance.employee_leave_balance import get_allocated_and_expired_leaves


# def execute(filters=None):
# 	columns, data = [], []
# 	return columns, data

def execute(filters=None):
	columns = get_columns(filters)
	data = get_data(filters)
	return columns, data


def get_columns(filters):
	columns =  [
		{
			"fieldname": "employee_code",
			"label": "Employee Code",
			"fieldtype": "Link",
			"options": "Employee",
			"width": 150,
		},
		{
			"fieldname": "employee_name",
			"label": "Employee Name",
			"fieldtype": "Data",
			"width": 200,
		},
		{
			"fieldname": "status",
			"label": "Status",
			"fieldtype": "Data",
			"width": 120,
		},
		{
			"fieldname": "confirmation_status",
			"label": "Confirmation Status",
			"fieldtype": "Data",
			"width": 160,
		},
		
		{
			"fieldname": "group_of_doj",
			"label": "Group of DOJ",
			"fieldtype": "Date",
			"width": 160,
		},
		{
			"fieldname": "confirmation_date",
			"label": "Confirmation Date",
			"fieldtype": "Datet",
			"width": 160,
		},
		{
			"fieldname": "company",
			"label": "Company",
			"fieldtype": "Link",
			"options": "Company",
			"width": 200,
		},
		{
			"fieldname": "leave_type",
			"label": "Leave Type",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "annual_quota",
			"label": "Annual Quota",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "opening_balance",
			"label": "Opening Balance",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "ytd_entitlement",
			"label": "YTD entitlement",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "no_of_leave_taken",
			"label": "No of leave taken",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "current_balance",
			"label": "Current Balance",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "carryforward_from_probation",
			"label": "Carryforward From Probation",
			"fieldtype": "Data",
			"width": 220,
		},
		
	]
	if filters.get("include_31_dec") == 1:
		columns.append({
			"fieldname": "carry_forwarded_as_on_31st_dec",
			"label": "Carry Forwarded as on 31st Dec",
			"fieldtype": "Data",
			"width": 250,
		})
	return columns

def get_data(filters):
	conditions = ""
	if filters.get("employee_id"):
		conditions += " AND te.name = '{0}'".format(filters.get("employee_id"))

	if filters.get("company"):
		conditions += " AND te.company = '{0}'".format(filters.get("company"))

	if filters.get("status"):
		conditions += " AND te.status = '{0}'".format(filters.get("status"))

	if filters.get("end_date"):
		today_date = filters.get("end_date")
		today_date = datetime.strptime(today_date, "%Y-%m-%d").date()
		conditions += " AND te.date_of_joining <= '{0}'".format(filters.get("end_date"))
	else:
		today_date = date.today()

	if filters.get("start_date"):
		first_day_of_year = filters.get("start_date")
		first_day_of_year = datetime.strptime(first_day_of_year, "%Y-%m-%d").date()
	else:
		first_day_of_year = datetime(today_date.year, 1, 1).date()
	
	last_day_of_year = datetime(today_date.year, 12, 31).date()


	query = """select 
					te.name as employee_code,
					te.employee_name as employee_name,
					te.status as status,
					te.confirmation_status as confirmation_status,
					te.company as company,
					'Privelege Leave' as leave_type,
					te.date_of_joining as group_of_doj,
					te.final_confirmation_date as confirmation_date,
					CASE 
						WHEN te.confirmation_status = 'Confirmed' THEN 30
						WHEN te.confirmation_status IN ('On Probation' , 'Probation extended') THEN 12
						ELSE NULL 
					END AS annual_quota
				from tabEmployee te 
				where 1 = 1 {0}
				order by te.date_of_joining desc
					""".format(conditions)
	data = frappe.db.sql(query, as_dict=True)

	for i in data:
		yy = get_allocated_and_expired_leaves(first_day_of_year, last_day_of_year, i.get("employee_code"), "Privilege Leave for Confirmed Employees")
		xx = get_allocated_and_expired_leaves(first_day_of_year, last_day_of_year, i.get("employee_code"), "Privilege Leave for Employees on Probation")
		print("............................................",xx)
		i["opening_balance"] = yy[-1] + xx[-1]
		ytd_entitlement = get_ytd_entitlement(i.get("employee_code"), today_date, first_day_of_year, last_day_of_year, i.get("confirmation_date"), i.get("confirmation_status"), i.get("group_of_doj"))
		i["ytd_entitlement"] = ytd_entitlement
		leave_query = """
			select 
				sum(tla.total_leave_days) as taken_leave
			from `tabLeave Application` tla 
			where tla.workflow_state = "Submitted" and tla.employee = "{0}" and tla.leave_type in ('Privilege Leave for Confirmed Employees', 'Privilege Leave for Employees on Probation') and tla.from_date between '{1}' and '{2}'
		""".format(i.get("employee_code"), first_day_of_year, last_day_of_year)
		leave_taken_data = frappe.db.sql(leave_query)

		taken_leave = leave_taken_data[0][0] if leave_taken_data[0][0] else 0
		i["no_of_leave_taken"] = taken_leave
		current_balance = (ytd_entitlement + yy[-1] + xx[-1]) - taken_leave
		i["current_balance"] = current_balance

		if i.get("confirmation_status") == "Confirmed":
			leave_used = frappe.db.sql("""
				SELECT
					IFNULL(la.total_leaves_allocated, 0) - IFNULL(SUM(lapp.total_leave_days), 0) AS leave_used
				FROM
					(
						SELECT total_leaves_allocated
						FROM `tabLeave Allocation`
						WHERE employee = %(employee)s
						AND leave_type = 'Privilege Leave for Employees on Probation'
						ORDER BY creation DESC
						LIMIT 1
					) la
				LEFT JOIN `tabLeave Application` lapp
					ON lapp.employee = %(employee)s
				AND lapp.leave_type = 'Privilege Leave for Employees on Probation'
				AND lapp.docstatus = 1;
			""", {"employee": i.get("employee_code")}, as_dict=True)[0].leave_used
		else:
			leave_used = 0
			
		i["carryforward_from_probation"] = leave_used
		# if leave_used > 5:
		# 	i["carryforward_from_probation"] = 5
		# else:
		# 	i["carryforward_from_probation"] = leave_used


		
		i['confirmation_date'] = formatdate(i['confirmation_date'], "dd-MM-yyyy")
		if filters.get("include_31_dec") == 1:
			if current_balance > 5:
				i["carry_forwarded_as_on_31st_dec"] = 5
			else:
				i["carry_forwarded_as_on_31st_dec"] = current_balance

	return data

def get_ytd_entitlement(employee, today_date, first_day_of_year, last_day_of_year, confirmation_date, confirmation_status, group_of_doj):
	today_date = today_date
	if confirmation_date < first_day_of_year and confirmation_status == "Confirmed":
		return 2.5 * today_date.month
	elif confirmation_date >= first_day_of_year and confirmation_date <= last_day_of_year:
		if confirmation_date.month == 12:
			x_confirmation_date = confirmation_date.replace(year=confirmation_date.year + 1, month=1, day=1)
		else:
			x_confirmation_date = confirmation_date.replace(month=confirmation_date.month + 1, day=1)
		if confirmation_status == "On Probation":
			probation_allocation = get_first_dates(first_day_of_year, today_date)
			ytd_entitlement = (len(probation_allocation) * 1) 
			return ytd_entitlement
		else:
			confiramtion_allocation = get_first_dates(x_confirmation_date, today_date)
			probation_allocation = get_first_dates(first_day_of_year, confirmation_date)
			ytd_entitlement = (len(confiramtion_allocation) * 2.5) + (len(probation_allocation) * 1) 
			return ytd_entitlement
	elif confirmation_date >= last_day_of_year and confirmation_status == "On Probation":
		if group_of_doj.month == 12:
			x_group_of_doj = group_of_doj.replace(year=group_of_doj.year + 1, month=1, day=1)
		else:
			x_group_of_doj = group_of_doj.replace(month=group_of_doj.month + 1, day=1)

		probation_allocation = get_first_dates(x_group_of_doj, today_date)
		ytd_entitlement = (len(probation_allocation) * 1) 
		return ytd_entitlement
	else:
		return 0
	

def get_first_dates(start_date, end_date):
	first_dates = []
	current_date = start_date.replace(day=1) 
	while current_date <= end_date:
		first_dates.append(current_date)
		if current_date.month == 12:
			current_date = current_date.replace(year=current_date.year + 1, month=1, day=1)
		else:
			current_date = current_date.replace(month=current_date.month + 1, day=1)

	return first_dates

