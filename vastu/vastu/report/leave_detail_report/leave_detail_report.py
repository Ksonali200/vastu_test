# Copyright (c) 2025, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import get_first_day, get_last_day, today, formatdate, getdate, add_months
from datetime import datetime, date, timedelta
from hrms.hr.report.employee_leave_balance.employee_leave_balance import get_allocated_and_expired_leaves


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
			"fieldname": "relieving_date",
			"label": "Relieving date",
			"fieldtype": "Date",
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


def get_holidays(employee, start_date, end_date):
    holiday_list = frappe.db.get_value("Employee", employee, "holiday_list")
    if not holiday_list:
        return []

    holiday_dates = frappe.db.get_all("Holiday", {
        "parent": holiday_list,
        "holiday_date": ["between", [start_date, end_date]]
    }, pluck="holiday_date")

    return set(getdate(h) for h in holiday_dates)


def get_actual_taken_leaves(employee, start_date, end_date):
    leave_apps = frappe.db.get_all(
        "Leave Application",
        filters={
            "docstatus": 1,
            "employee": employee,
            "leave_type": ["in", [
                "Privilege Leave for Confirmed Employees",
                "Privilege Leave for Employees on Probation"
            ]],
            "from_date": ["<=", end_date],
            "to_date": [">=", start_date],
        },
        fields=["from_date", "to_date", "half_day", "half_day_date"]
    )

    actual_leave_days = 0
    holidays = get_holidays(employee, start_date, end_date)

    for leave in leave_apps:
        from_dt = max(getdate(leave.from_date), start_date)
        to_dt = min(getdate(leave.to_date), end_date)

        day = from_dt
        while day <= to_dt:
            if day in holidays:
                day += timedelta(days=1)
                continue

            if leave.half_day and getdate(leave.half_day_date) == day:
                actual_leave_days += 0.5
            else:
                actual_leave_days += 1

            day += timedelta(days=1)

    return actual_leave_days


def get_actual_leave_allocated(employee, leave_type, from_date, to_date):
    allocations = frappe.db.sql("""
        SELECT SUM(la.total_leaves_allocated)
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

	
def get_ytd_entitlement(employee, to_date, confirmation_date, confirmation_status, doj, from_date, relieving_date=None):
	from calendar import monthrange

	if not doj:
		return 0

	ytd = 0
	doj = getdate(doj)
	confirmation_date = getdate(confirmation_date) if confirmation_date else None
	relieving_date = getdate(relieving_date) if relieving_date else None

	start_month = date(from_date.year, 1, 1)
	end_month = date(to_date.year, to_date.month, 1)

	current = start_month
	while current <= end_month:
		month_start = current
		last_day = monthrange(current.year, current.month)[1]
		month_end = date(current.year, current.month, last_day)

		# Skip if joined in or after this month
		if doj >= month_start:
			current = add_months(current, 1)
			continue

		# Skip if relieved before this month
		if relieving_date and relieving_date < month_start:
			current = add_months(current, 1)
			continue

		# Default: Probation entitlement
		leave_entitlement = 1

		# Apply confirmed leave only if:
		# 1. Status = Confirmed
		# 2. Confirmation date is before current month (not in same month)
		if confirmation_status == "Confirmed" and confirmation_date:
			if confirmation_date < month_start:
				leave_entitlement = 2.5

		ytd += leave_entitlement
		current = add_months(current, 1)

	return ytd


def add_months(source_date, months):
	from calendar import monthrange
	month = source_date.month - 1 + months
	year = source_date.year + month // 12
	month = month % 12 + 1
	day = min(source_date.day, monthrange(year, month)[1])
	return date(year, month, day)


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
			(te.relieving_date IS NULL 
			 AND COALESCE(te.entity_date_of_joining, te.date_of_joining) <= '{to_date}'
			)
			OR
			(te.relieving_date IS NOT NULL 
			 AND COALESCE(te.entity_date_of_joining, te.date_of_joining) <= '{to_date}'
			 AND te.relieving_date >= '{from_date}'
			)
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
			te.entity_date_of_joining,
			te.date_of_joining,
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

	# convert and filter
	data = [
		d for d in data
		if not d['relieving_date'] or getdate(d['relieving_date']) >= from_date
	]



	for i in data:
		emp_code = i["employee_code"]
		full_name = i["employee_name"]

		# Convert dates safely
		entity_doj = getdate(i["entity_date_of_joining"]) if i.get("entity_date_of_joining") else None
		normal_doj = getdate(i["date_of_joining"]) if i.get("date_of_joining") else None
		relieving_date = getdate(i["relieving_date"]) if i.get("relieving_date") else None
		confirmation_date = getdate(i["confirmation_date"]) if i.get("confirmation_date") else None

		# Decide group_of_doj manually
		i["group_of_doj"] = normal_doj
		i["confirmation_date"] = confirmation_date
		i["relieving_date"] = relieving_date

		opening_balance = 0
		taken_leave = 0
		from_leave_took = date(from_date.year, 1, 1)

		# ---- Transfer Case ----
		if entity_doj and entity_doj.year == date.today().year:
			old_emp = frappe.get_all(
				"Employee",
				filters={"employee_name": full_name},
				order_by="creation asc",
				fields=["name"],
				limit=1
			)
			if old_emp:
				old_emp_id = old_emp[0].name

				# Carry forward for old employee
				cf_old = frappe.db.sql("""
					SELECT SUM(leaves) AS carry_forwarded
					FROM `tabLeave Ledger Entry`
					WHERE employee = %(employee)s
					AND leave_type IN (
						'Privilege Leave for Confirmed Employees',
						'Privilege Leave for Employees on Probation'
					)
					AND is_carry_forward = 1
					AND docstatus = 1
					AND YEAR(from_date) = YEAR(CURDATE())
				""", {"employee": old_emp_id}, as_dict=True)[0].carry_forwarded or 0

				# Taken leaves for old employee
				taken_old = get_actual_taken_leaves(old_emp_id, from_leave_took, to_date)

				opening_balance += cf_old
				taken_leave += taken_old

			# Always include new employee as well
			cf_new = frappe.db.sql("""
				SELECT SUM(leaves) AS carry_forwarded
				FROM `tabLeave Ledger Entry`
				WHERE employee = %(employee)s
				AND leave_type IN (
					'Privilege Leave for Confirmed Employees',
					'Privilege Leave for Employees on Probation'
				)
				AND is_carry_forward = 1
				AND docstatus = 1
				AND YEAR(from_date) = YEAR(CURDATE())
			""", {"employee": emp_code}, as_dict=True)[0].carry_forwarded or 0

			taken_new = get_actual_taken_leaves(emp_code, from_leave_took, to_date)

			opening_balance += cf_new
			taken_leave += taken_new

		# ---- Normal Case ----
		else:
			carry_forward_entries = frappe.db.sql("""
				SELECT SUM(leaves) AS carry_forwarded
				FROM `tabLeave Ledger Entry`
				WHERE employee = %(employee)s
				AND leave_type IN (
					'Privilege Leave for Confirmed Employees',
					'Privilege Leave for Employees on Probation'
				)
				AND is_carry_forward = 1
				AND docstatus = 1
				AND YEAR(from_date) = YEAR(CURDATE())
			""", {"employee": emp_code}, as_dict=True)

			opening_balance = carry_forward_entries[0].carry_forwarded or 0
			taken_leave = get_actual_taken_leaves(emp_code, from_leave_took, to_date)

		i["opening_balance"] = opening_balance

		# YTD entitlement (you may decide if this should also check old_emp_id)
		ytd_entitlement = get_ytd_entitlement(
			emp_code,
			to_date,
			i.get("confirmation_date"),
			i.get("confirmation_status"),
			i.get("group_of_doj"),
			from_date,
			relieving_date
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

		# Save taken leaves
		i["no_of_leave_taken"] = taken_leave

		# Current Balance = Opening + YTD - Taken
		current_balance = opening_balance + ytd_entitlement - taken_leave
		i["current_balance"] = current_balance

		# Carry forward from Probation (only if confirmed)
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

