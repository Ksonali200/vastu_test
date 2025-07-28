# Copyright (c) 2025, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import get_first_day, get_last_day, today, formatdate, getdate
from datetime import datetime, date, timedelta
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
			"fieldname": "actual_allocated",
			"label": "Actual entitlement",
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

# def get_data(filters):
# 	conditions = ""
# 	if filters.get("employee_id"):
# 		conditions += " AND te.name = '{0}'".format(filters.get("employee_id"))

# 	if filters.get("company"):
# 		conditions += " AND te.company = '{0}'".format(filters.get("company"))

# 	if filters.get("status"):
# 		conditions += " AND te.status = '{0}'".format(filters.get("status"))

# 	# if filters.get("end_date"):
# 	# 	today_date = filters.get("end_date")
# 	# 	today_date = datetime.strptime(today_date, "%Y-%m-%d").date()
# 	# 	conditions += " AND te.date_of_joining <= '{0}'".format(filters.get("end_date"))
# 	# else:
# 	# 	today_date = date.today()

# 	# if filters.get("start_date"):
# 	# 	first_day_of_year = filters.get("start_date")
# 	# 	first_day_of_year = datetime.strptime(first_day_of_year, "%Y-%m-%d").date()
# 	# else:
# 	# 	first_day_of_year = datetime(today_date.year, 1, 1).date()
	
# 	from datetime import datetime, date

# 	end_date_str = filters.get("end_date")
# 	start_date_str = filters.get("start_date")

# 	# Safely parse end_date or use today's date
# 	if end_date_str and end_date_str.strip():
# 		today_date = datetime.strptime(end_date_str.strip(), "%Y-%m-%d").date()
# 		conditions += " AND te.date_of_joining <= '{0}'".format(today_date)
# 	else:
# 		today_date = date.today()

# 	# Safely parse start_date or use Jan 1st of the current year
# 	if start_date_str and start_date_str.strip():
# 		first_day_of_year = datetime.strptime(start_date_str.strip(), "%Y-%m-%d").date()
# 	else:
# 		first_day_of_year = date(today_date.year, 1, 1)

# 	last_day_of_year = datetime(today_date.year, 12, 31).date()


# 	query = """select 
# 					te.name as employee_code,
# 					te.employee_name as employee_name,
# 					te.status as status,
# 					te.confirmation_status as confirmation_status,
# 					te.company as company,
# 					'Privelege Leave' as leave_type,
# 					te.date_of_joining as group_of_doj,
# 					te.final_confirmation_date as confirmation_date,
# 					CASE 
# 						WHEN te.confirmation_status = 'Confirmed' THEN 30
# 						WHEN te.confirmation_status IN ('On Probation' , 'Probation extended') THEN 12
# 						ELSE NULL 
# 					END AS annual_quota
# 				from tabEmployee te 
# 				where 1 = 1 {0}
# 				order by te.date_of_joining desc
# 					""".format(conditions)
# 	data = frappe.db.sql(query, as_dict=True)

# 	for i in data:
# 		yy = get_allocated_and_expired_leaves(first_day_of_year, last_day_of_year, i.get("employee_code"), "Privilege Leave for Confirmed Employees")
# 		xx = get_allocated_and_expired_leaves(first_day_of_year, last_day_of_year, i.get("employee_code"), "Privilege Leave for Employees on Probation")
# 		print("............................................",xx)
# 		i["opening_balance"] = yy[-1] + xx[-1]
# 		ytd_entitlement = get_ytd_entitlement(i.get("employee_code"), today_date, first_day_of_year, last_day_of_year, i.get("confirmation_date"), i.get("confirmation_status"), i.get("group_of_doj"))
# 		i["ytd_entitlement"] = ytd_entitlement

# 		# leave_query = """
# 		# 	select 
# 		# 		sum(tla.total_leave_days) as taken_leave
# 		# 	from `tabLeave Application` tla 
# 		# 	where tla.workflow_state = "Submitted" and tla.employee = "{0}" and tla.leave_type in ('Privilege Leave for Confirmed Employees', 'Privilege Leave for Employees on Probation') and tla.from_date between '{1}' and '{2}'
# 		# """.format(i.get("employee_code"), first_day_of_year, last_day_of_year)
# 		# leave_taken_data = frappe.db.sql(leave_query)

# 		leave_query = """
# 			select 
# 				sum(tla.total_leave_days) as taken_leave
# 			from `tabLeave Application` tla 
# 			where tla.workflow_state = "Submitted" 
# 			and tla.employee = %(employee)s
# 			and tla.leave_type in ('Privilege Leave for Confirmed Employees', 'Privilege Leave for Employees on Probation') 
# 			and tla.from_date between %(start_date)s and %(end_date)s
# 		""".strip()

# 		leave_taken_data = frappe.db.sql(leave_query, {
# 			"employee": i.get("employee_code"),
# 			"start_date": first_day_of_year,
# 			"end_date": today_date
# 		})


# 		taken_leave = leave_taken_data[0][0] if leave_taken_data[0][0] else 0
# 		i["no_of_leave_taken"] = taken_leave
# 		current_balance = (ytd_entitlement + yy[-1] + xx[-1]) - taken_leave
# 		i["current_balance"] = current_balance

# 		if i.get("confirmation_status") == "Confirmed":
# 			leave_used = frappe.db.sql("""
# 				SELECT
# 					IFNULL(la.total_leaves_allocated, 0) - IFNULL(SUM(lapp.total_leave_days), 0) AS leave_used
# 				FROM
# 					(
# 						SELECT total_leaves_allocated
# 						FROM `tabLeave Allocation`
# 						WHERE employee = %(employee)s
# 						AND leave_type = 'Privilege Leave for Employees on Probation'
# 						ORDER BY creation DESC
# 						LIMIT 1
# 					) la
# 				LEFT JOIN `tabLeave Application` lapp
# 					ON lapp.employee = %(employee)s
# 				AND lapp.leave_type = 'Privilege Leave for Employees on Probation'
# 				AND lapp.docstatus = 1;
# 			""", {"employee": i.get("employee_code")}, as_dict=True)[0].leave_used
# 		else:
# 			leave_used = 0
			
# 		i["carryforward_from_probation"] = leave_used
# 		# if leave_used > 5:
# 		# 	i["carryforward_from_probation"] = 5
# 		# else:
# 		# 	i["carryforward_from_probation"] = leave_used


		
# 		i['confirmation_date'] = formatdate(i['confirmation_date'], "dd-MM-yyyy")
# 		if filters.get("include_31_dec") == 1:
# 			if current_balance > 5:
# 				i["carry_forwarded_as_on_31st_dec"] = 5
# 			else:
# 				i["carry_forwarded_as_on_31st_dec"] = current_balance

# 	return data


# def get_data(filters):
# 	from_date_str = filters.get("start_date")
# 	to_date_str = filters.get("end_date")

# 	# Parse filters or use defaults
# 	from_date = getdate(from_date_str) if from_date_str else date(date.today().year, 1, 1)
# 	to_date = getdate(to_date_str) if to_date_str else date.today()
# 	one_day_before = from_date - timedelta(days=1)

# 	conditions = " AND te.status IN ('Active', 'Resigned')"
# 	if filters.get("employee_id"):
# 		conditions += " AND te.name = '{0}'".format(filters.get("employee_id"))
# 	if filters.get("company"):
# 		conditions += " AND te.company = '{0}'".format(filters.get("company"))
# 	if filters.get("status"):
# 		conditions += " AND te.status = '{0}'".format(filters.get("status"))

# 	# Only include employees joined before end of period
# 	conditions += f" AND te.date_of_joining <= '{to_date}'"

# 	query = f"""
# 		SELECT 
# 			te.name as employee_code,
# 			te.employee_name,
# 			te.status,
# 			te.confirmation_status,
# 			te.company,
# 			'Privilege Leave' as leave_type,
# 			te.date_of_joining as group_of_doj,
# 			te.final_confirmation_date as confirmation_date,
# 			CASE 
# 				WHEN te.confirmation_status = 'Confirmed' THEN 30
# 				WHEN te.confirmation_status IN ('On Probation', 'Probation extended') THEN 12
# 				ELSE NULL 
# 			END AS annual_quota
# 		FROM `tabEmployee` te 
# 		WHERE 1=1 {conditions}
# 		ORDER BY te.date_of_joining DESC
# 	"""

# 	data = frappe.db.sql(query, as_dict=True)

# 	for i in data:
# 		emp_code = i["employee_code"]

# 		# Opening Balance: Leave carry forward from previous year
# 		yy = get_allocated_and_expired_leaves(from_date.replace(year=from_date.year - 1), one_day_before, emp_code, "Privilege Leave for Confirmed Employees")
# 		xx = get_allocated_and_expired_leaves(from_date.replace(year=from_date.year - 1), one_day_before, emp_code, "Privilege Leave for Employees on Probation")
# 		opening_balance = yy[-1] + xx[-1]
# 		i["opening_balance"] = opening_balance

# 		# YTD Entitlement in current period
# 		ytd_entitlement = get_ytd_entitlement(
# 			emp_code,
# 			to_date,
# 			from_date,
# 			to_date,
# 			i.get("confirmation_date"),
# 			i.get("confirmation_status"),
# 			i.get("group_of_doj")
# 		)
# 		i["ytd_entitlement"] = ytd_entitlement

# 		# Actual Allocated Leaves in period (confirmed + probation)
# 		confirmed_alloc = get_actual_leave_allocated(
# 			emp_code,
# 			"Privilege Leave for Confirmed Employees",
# 			from_date,
# 			to_date
# 		)
# 		probation_alloc = get_actual_leave_allocated(
# 			emp_code,
# 			"Privilege Leave for Employees on Probation",
# 			from_date,
# 			to_date
# 		)
# 		i["actual_allocated"] = confirmed_alloc + probation_alloc

# 		# Leave Taken in Period (overlap-safe)
# 		leave_query = """
# 			SELECT SUM(tla.total_leave_days)
# 			FROM `tabLeave Application` tla 
# 			WHERE tla.docstatus = 1
# 			AND tla.employee = %(employee)s
# 			AND tla.leave_type IN (
# 				'Privilege Leave for Confirmed Employees',
# 				'Privilege Leave for Employees on Probation'
# 			)
# 			AND (
# 				tla.from_date BETWEEN %(start_date)s AND %(end_date)s
# 				OR tla.to_date BETWEEN %(start_date)s AND %(end_date)s
# 				OR (tla.from_date <= %(start_date)s AND tla.to_date >= %(end_date)s)
# 			)
# 		"""
        
# 		leave_taken_data = frappe.db.sql(leave_query, {
# 			"employee": emp_code,
# 			"start_date": from_date,
# 			"end_date": to_date
# 		})
# 		taken_leave = leave_taken_data[0][0] if leave_taken_data[0][0] else 0
# 		i["no_of_leave_taken"] = taken_leave
# 		frappe.log_error(f"{i['employee_code']} -> from_date: {from_date} -> to_date : {to_date}")

# 		# Current Balance = Opening + Entitlement - Taken
# 		current_balance = opening_balance + ytd_entitlement - taken_leave
# 		i["current_balance"] = current_balance

# 		# Carryforward from Probation (if confirmed)
# 		if i.get("confirmation_status") == "Confirmed":
# 			leave_used = frappe.db.sql("""
# 				SELECT
# 					IFNULL(la.total_leaves_allocated, 0) - IFNULL(SUM(lapp.total_leave_days), 0) AS leave_used
# 				FROM (
# 					SELECT total_leaves_allocated
# 					FROM `tabLeave Allocation`
# 					WHERE employee = %(employee)s
# 					AND leave_type = 'Privilege Leave for Employees on Probation'
# 					ORDER BY creation DESC
# 					LIMIT 1
# 				) la
# 				LEFT JOIN `tabLeave Application` lapp
# 					ON lapp.employee = %(employee)s
# 					AND lapp.leave_type = 'Privilege Leave for Employees on Probation'
# 					AND lapp.docstatus = 1
# 			""", {"employee": emp_code}, as_dict=True)[0].leave_used or 0
# 		else:
# 			leave_used = 0

# 		i["carryforward_from_probation"] = leave_used

# 		# Carry forward as on 31st Dec logic
# 		if filters.get("include_31_dec") == 1:
# 			# Max carry forward capped at 5
# 			i["carry_forwarded_as_on_31st_dec"] = min(current_balance, 5)

# 		# Format date
# 		if i.get("confirmation_date"):
# 			i["confirmation_date"] = formatdate(i["confirmation_date"], "dd-MM-yyyy")

# 	return data


def get_data(filters):
	from_date_str = filters.get("start_date")
	to_date_str = filters.get("end_date")

	# Parse filters or use defaults
	from_date = getdate(from_date_str) if from_date_str else date(date.today().year, 1, 1)
	to_date = getdate(to_date_str) if to_date_str else date.today()
	# one_day_before = from_date - timedelta(days=1)

	conditions = ""
	# conditions = " AND te.status IN ('Active', 'Resigned')"
	if filters.get("employee_id"):
		conditions += f" AND te.name = '{filters.get('employee_id')}'"
	if filters.get("company"):
		conditions += f" AND te.company = '{filters.get('company')}'"
	if filters.get("status"):
		conditions += f" AND te.status = '{filters.get('status')}'"

	# Only include employees joined before end of period
	conditions += f"""
		AND (
			(te.relieving_date IS NULL AND te.date_of_joining <= '{to_date}')
			OR
			(te.relieving_date IS NOT NULL AND te.date_of_joining <= '{to_date}' AND te.relieving_date >= '{from_date}')
		)
	"""

	query = f"""
		SELECT 
			te.name as employee_code,
			te.employee_name,
			te.status,
			te.confirmation_status,
			te.company,
			'Privilege Leave' as leave_type,
			te.date_of_joining as group_of_doj,
			te.final_confirmation_date as confirmation_date,
			te.relieving_date,
			CASE 
				WHEN te.confirmation_status = 'Confirmed' THEN 30
				WHEN te.confirmation_status IN ('On Probation', 'Probation extended') THEN 12
				ELSE NULL 
			END AS annual_quota
		FROM `tabEmployee` te 
		WHERE 1=1 {conditions}
		ORDER BY te.date_of_joining DESC
	"""

	data = frappe.db.sql(query, as_dict=True)

	for i in data:
		emp_code = i["employee_code"]

		i["group_of_doj"] = getdate(i["group_of_doj"])
		i["confirmation_date"] = getdate(i["confirmation_date"]) if i.get("confirmation_date") else None
		i["relieving_date"] = getdate(i["relieving_date"]) if i.get("relieving_date") else None

		# Opening Balance: Leave carry forward from previous year
		# yy = get_allocated_and_expired_leaves(from_date.replace(year=from_date.year - 1), one_day_before, emp_code, "Privilege Leave for Confirmed Employees")
		# xx = get_allocated_and_expired_leaves(from_date.replace(year=from_date.year - 1), one_day_before, emp_code, "Privilege Leave for Employees on Probation")
		# opening_balance = yy[-1] + xx[-1]
		opening_balance = 0

		carry_forward_entries = frappe.db.sql("""
			SELECT SUM(leaves) AS carry_forwarded
			FROM `tabLeave Ledger Entry`
			WHERE employee = %(employee)s
			AND leave_type IN (
				'Privilege Leave for Confirmed Employees',
				'Privilege Leave for Employees on Probation'
			)
			AND is_carry_forward = 1
			AND creation BETWEEN %(start_date)s AND %(end_date)s
			AND docstatus = 1
		""", {
			"employee": emp_code,
			"start_date": from_date,
			"end_date": to_date
		}, as_dict=True)

		opening_balance = carry_forward_entries[0].carry_forwarded or 0

		i["opening_balance"] = opening_balance

		cur_date = date.today()
		# YTD Entitlement
		ytd_entitlement = get_ytd_entitlement(
			emp_code,
			to_date,
			from_date,
			cur_date,
			i.get("confirmation_date"),
			i.get("confirmation_status"),
			i.get("group_of_doj"),
			i.get("relieving_date")
		)
		i["ytd_entitlement"] = ytd_entitlement

		# Actual Allocated Leaves
		confirmed_alloc = get_actual_leave_allocated(
			emp_code,
			"Privilege Leave for Confirmed Employees",
			from_date,
			to_date
		)
		probation_alloc = get_actual_leave_allocated(
			emp_code,
			"Privilege Leave for Employees on Probation",
			from_date,
			to_date
		)
		i["actual_allocated"] = confirmed_alloc + probation_alloc

		# Leave Taken
		leave_query = """
			SELECT SUM(tla.total_leave_days)
			FROM `tabLeave Application` tla 
			WHERE tla.docstatus = 1
			AND tla.employee = %(employee)s
			AND tla.leave_type IN (
				'Privilege Leave for Confirmed Employees',
				'Privilege Leave for Employees on Probation'
			)
			AND (
				tla.from_date BETWEEN %(start_date)s AND %(end_date)s
				OR tla.to_date BETWEEN %(start_date)s AND %(end_date)s
				OR (tla.from_date <= %(start_date)s AND tla.to_date >= %(end_date)s)
			)
		"""
		leave_taken_data = frappe.db.sql(leave_query, {
			"employee": emp_code,
			"start_date": from_date,
			"end_date": to_date
		})
		taken_leave = leave_taken_data[0][0] if leave_taken_data[0][0] else 0
		i["no_of_leave_taken"] = taken_leave

		# Current Balance = Opening + YTD - Taken
		current_balance = opening_balance + ytd_entitlement - taken_leave
		i["current_balance"] = current_balance

		# Carryforward from Probation
		if i.get("confirmation_status") == "Confirmed":
			leave_used = frappe.db.sql("""
				SELECT
					IFNULL(la.total_leaves_allocated, 0) - IFNULL(SUM(lapp.total_leave_days), 0) AS leave_used
				FROM (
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
					AND lapp.docstatus = 1
			""", {"employee": emp_code}, as_dict=True)[0].leave_used or 0
		else:
			leave_used = 0

		i["carryforward_from_probation"] = leave_used

		# Carry forward as on 31st Dec (if enabled)
		if filters.get("include_31_dec") == 1:
			i["carry_forwarded_as_on_31st_dec"] = min(current_balance, 5)

		# Format confirmation date for display
		if i.get("confirmation_date"):
			i["confirmation_date"] = formatdate(i["confirmation_date"], "dd-MM-yyyy")

	return data



def get_actual_leave_allocated(employee, leave_type, from_date, to_date):
    allocations = frappe.db.sql("""
        SELECT SUM(la.new_leaves_allocated)
        FROM `tabLeave Allocation` la
        WHERE la.employee = %s
          AND la.leave_type = %s
          AND la.docstatus = 1
          AND la.from_date <= %s
          AND la.to_date >= %s
          AND EXISTS (
              SELECT 1
              FROM `tabLeave Ledger Entry` lle
              WHERE lle.transaction_name = la.name
                AND lle.is_expired = 0
          )
    """, (employee, leave_type, to_date, from_date))[0][0]

    return allocations or 0

# def get_ytd_entitlement(employee, today_date, first_day_of_year, last_day_of_year, confirmation_date, confirmation_status, group_of_doj):
# 	today_date = today_date
# 	if confirmation_date < first_day_of_year and confirmation_status == "Confirmed":
# 		return 2.5 * today_date.month
# 	elif confirmation_date >= first_day_of_year and confirmation_date <= last_day_of_year:
# 		if confirmation_date.month == 12:
# 			x_confirmation_date = confirmation_date.replace(year=confirmation_date.year + 1, month=1, day=1)
# 		else:
# 			x_confirmation_date = confirmation_date.replace(month=confirmation_date.month + 1, day=1)
# 		if confirmation_status == "On Probation":
# 			probation_allocation = get_first_dates(first_day_of_year, today_date)
# 			ytd_entitlement = (len(probation_allocation) * 1) 
# 			return ytd_entitlement
# 		else:
# 			confiramtion_allocation = get_first_dates(x_confirmation_date, today_date)
# 			probation_allocation = get_first_dates(first_day_of_year, confirmation_date)
# 			ytd_entitlement = (len(confiramtion_allocation) * 2.5) + (len(probation_allocation) * 1) 
# 			return ytd_entitlement
# 	elif confirmation_date >= last_day_of_year and confirmation_status == "On Probation":
# 		if group_of_doj.month == 12:
# 			x_group_of_doj = group_of_doj.replace(year=group_of_doj.year + 1, month=1, day=1)
# 		else:
# 			x_group_of_doj = group_of_doj.replace(month=group_of_doj.month + 1, day=1)

# 		probation_allocation = get_first_dates(x_group_of_doj, today_date)
# 		ytd_entitlement = (len(probation_allocation) * 1) 
# 		return ytd_entitlement
# 	else:
# 		return 0
	


# def get_ytd_entitlement(employee, today_date, first_day_of_year, last_day_of_year, confirmation_date, confirmation_status, group_of_doj):

# 	def next_month_start(d):
# 		if d.month == 12:
# 			return d.replace(year=d.year + 1, month=1, day=1)
# 		return d.replace(month=d.month + 1, day=1)

# 	today_date = getdate(today_date)
# 	first_day_of_year = getdate(first_day_of_year)
# 	last_day_of_year = getdate(last_day_of_year)
# 	group_of_doj = getdate(group_of_doj)
# 	confirmation_date = getdate(confirmation_date) if confirmation_date else None

# 	# ✅ Case 1: Confirmed before year started
# 	if confirmation_status == "Confirmed" and confirmation_date and confirmation_date < first_day_of_year:
# 		months = get_first_dates(first_day_of_year, today_date)
# 		return len(months) * 2.5

# 	# ✅ Case 2: Confirmed during this year
# 	elif confirmation_status == "Confirmed" and confirmation_date and first_day_of_year <= confirmation_date <= last_day_of_year:
# 		confirmed_start = next_month_start(confirmation_date)
# 		doj_start = next_month_start(group_of_doj)

# 		probation_months = get_first_dates(doj_start, confirmation_date)
# 		confirmed_months = get_first_dates(confirmed_start, today_date)

# 		return len(probation_months) * 1 + len(confirmed_months) * 2.5

# 	# ✅ Case 3: Still on probation this year
# 	elif confirmation_status in ("On Probation", "Probation extended"):
# 		start_date = max(first_day_of_year, next_month_start(group_of_doj))
# 		probation_months = get_first_dates(start_date, today_date)
# 		return len(probation_months) * 1

# 	return 0

def get_ytd_entitlement(employee, today_date, first_day_of_year, last_day_of_year, confirmation_date, confirmation_status, group_of_doj, relieving_date=None):
	from dateutil.relativedelta import relativedelta

	def month_iter(start_date, end_date):
		cur = date(start_date.year, start_date.month, 1)
		while cur <= end_date:
			yield cur
			cur += relativedelta(months=1)

	today_date = getdate(today_date)
	first_day_of_year = getdate(first_day_of_year)
	last_day_of_year = getdate(last_day_of_year)
	group_of_doj = getdate(group_of_doj)
	confirmation_date = getdate(confirmation_date) if confirmation_date else None
	relieving_date = getdate(relieving_date) if relieving_date else None

	ytd = 0
	for month_start in month_iter(first_day_of_year, today_date):
		# Skip if not joined yet
		if group_of_doj > month_start:
			continue

		# Skip if relieved before this month
		if relieving_date and relieving_date < month_start:
			continue

		# Entitlement logic
		if confirmation_status == "Confirmed":
			if confirmation_date and month_start < confirmation_date:
				ytd += 1  # Before confirmation
			else:
				ytd += 2.5  # After confirmation
		else:
			ytd += 1

	return ytd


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

