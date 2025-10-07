from calendar import monthrange
from itertools import groupby

import frappe
from frappe import _
from frappe.query_builder.functions import Count, Extract, Sum, Concat, Cast ,LiteralValue,Concat_ws
from frappe.utils import cint, cstr, getdate
import datetime
import calendar
import json


Filters = frappe._dict

status_map = {
	"Present": "P",
	"Absent": "A",
	"Half Day": "HD",
	"Work From Home": "WFH",
	"On Leave": "PL",
	"Holiday": "H",
	"Weekly Off": "WO",
	"Leave Without Pay": "LWP",
	"Maternity Leave": "ML",
	"Paternity Leave": "PTL",
	"Sick Leave": "SL",
	"Wellness Leave":"WL",
	"Sabbatical" : "SB",
	"Floating Holiday" : "FH",
	"Bereavement Leave": "BL"
}

day_abbr = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def execute(filters: Filters | None = None) -> tuple:
	filters = frappe._dict(filters or {})

	# if not (filters.month and filters.year):
	# 	frappe.throw(_("Please select month and year OR From Date and To Date."))

	if not (filters.month and filters.year) and not (filters.from_date and filters.to_date):
		frappe.throw(_("Please select month and year OR From Date and To Date."))	

	
	attendance_map = get_attendance_map(filters)
	if not attendance_map:
		frappe.msgprint (_("No attendance records found."), alert=True, indicator="orange")
		return [], [], None, None

	columns = get_columns(filters)
	data = get_data(filters, attendance_map)


	if not data:
		frappe.msgprint(_("No attendance records found for this criteria."), alert=True, indicator="orange")
		return columns, [], None, None

	# message = get_message() if not filters.summarized_view else ""
	message = get_message() if not filters.get("summarized_view") else ""
	chart = get_chart_data(attendance_map, filters)


	# print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>",data)
	return columns, data, message, chart


def get_message() -> str:
    message = ""
    colors = ["green", "red", "orange", "green", "#318AD8", "", "", "", "", "", "", "","purple", "blue", "#566573"]

    count = 0
    for status, abbr in status_map.items():
        message += f"""
            <span style='border-left: 2px solid {colors[count]}; padding-right: 12px; padding-left: 5px; margin-right: 3px;'>
                {status} - {abbr}
            </span>
        """
        count += 1

    return message



def get_columns(filters: Filters) -> list[dict]:
	columns = []

	if filters.group_by:
		options_mapping = {
			"Branch": "Branch",
			"Grade": "Employee Grade",
			"Department": "Department",
			"Designation": "Designation",
		}
		options = options_mapping.get(filters.group_by)
		columns.append(
			{
				"label": _(filters.group_by),
				"fieldname": frappe.scrub(filters.group_by),
				"fieldtype": "Link",
				"options": options,
				"width": 120,
			}
		)

	columns.extend(
		[
			{
				"label": _("Employee"),
				"fieldname": "employee",
				"fieldtype": "Data",
				# "options": "Employee",
				"width": 135,
			},
			{"label": _("Employee Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 120},

			{"label": _("Status"), "fieldname": "status", "fieldtype": "data", "width":120},

			{"label": _("Company"), "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 300},
		]
	)

	if filters.summarized_view:
		columns.extend(
			[	
				{
					"label": _("Total Present"),
					"fieldname": "total_present",
					"fieldtype": "Float",
					"width": 110,
				},
				{"label": _("Total Leaves"), "fieldname": "total_leaves", "fieldtype": "Float", "width": 110},
				{"label": _("Total Absent"), "fieldname": "total_absent", "fieldtype": "Float", "width": 110},
				{
					"label": _("Total Holidays"),
					"fieldname": "total_holidays",
					"fieldtype": "Float",
					"width": 120,
				},
				{
					"label": _("Unmarked Days"),
					"fieldname": "unmarked_days",
					"fieldtype": "Float",
					"width": 130,
				},
			]
		)
		columns.extend(get_columns_for_leave_types())
		columns.extend(
			[
				{
					"label": _("Total Late Entries"),
					"fieldname": "total_late_entries",
					"fieldtype": "Float",
					"width": 140,
				},
				{
					"label": _("Total Early Exits"),
					"fieldname": "total_early_exits",
					"fieldtype": "Float",
					"width": 140,
				},
				{
					"label": _("Total Leave Request Pending for Approval"),
					"fieldname": "total_leave_r_p_a",
					"fieldtype": "Float",
					"width": 300,
				},
				{
					"label": _("Total Regularization Request Pending for Approval"),
					"fieldname": "total_regula_r_p_a",
					"fieldtype": "Float",
					"width": 350,
				},
				{
					"label": _("Total Weekly Off"),
					"fieldname": "total_weekly_off",
					"fieldtype": "Float",
					"width": 160,
				},
				{
					"label": _("Actual Present Days"),
					"fieldname": "actual_present_days",
					"fieldtype": "Float",
					"width": 180,
				},
				{
					"label": _("Actual LOP"),
					"fieldname": "actual_lop",
					"fieldtype": "Float",
					"width": 140,
				},
				{
					"label": _("Total Days Check"),
					"fieldname": "total_days_check",
					"fieldtype": "Float",
					"width": 180,
				},
			]
		)
	else:
		columns.append({"label": _("Shift"), "fieldname": "shift", "fieldtype": "Data", "width": 120})
		columns.extend(get_columns_for_days(filters))

	return columns


def get_columns_for_leave_types() -> list[dict]:
	leave_types = frappe.db.get_all("Leave Type", pluck="name")
	types = []
	for entry in leave_types:
		types.append({"label": entry, "fieldname": frappe.scrub(entry), "fieldtype": "Float", "width": 120})

	return types


def get_columns_for_days(filters: Filters) -> list[dict]:
	days = []
	# print("..............days...............",days)
	if filters.from_date and filters.to_date:
		from_date = datetime.datetime.strptime(filters.from_date, '%Y-%m-%d')
		to_date = datetime.datetime.strptime(filters.to_date, '%Y-%m-%d')
		date_list = []
    
		# Current date initialized as the start_date
		current_date = from_date
		
		# Loop through until the current_date is after the end_date
		while current_date <= to_date:
			# Append the current date to the list
			date_list.append(current_date)
			
			# Increment the current date by 1 day
			current_date += datetime.timedelta(days=1)
		# print("...............date_list.....................",date_list)
		for day in date_list:
			day1 = cstr(day.day)
			month1 = cstr(day.month)
			x_day = f"{day1}-{month1}"
			date_str = day.strftime('%Y-%m-%d')

			weekday = day_abbr[getdate(date_str).weekday()]
			# sets days as 1 Mon, 2 Tue, 3 Wed
			label = f"{day1} {weekday}"
			days.append({"label": label, "fieldtype": "Data", "fieldname": x_day, "width": 65}) 
	else:	
		total_days = get_total_days_in_month(filters)
		for day in range(1, total_days + 1):
			day = cstr(day)
			# forms the dates from selected year and month from filters
			date = f"{cstr(filters.year)}-{cstr(filters.month)}-{day}"
			# gets abbr from weekday number
			weekday = day_abbr[getdate(date).weekday()]
			# sets days as 1 Mon, 2 Tue, 3 Wed
			label = f"{day} {weekday}"
			x_day = f"{day}-{cstr(filters.month)}"
			days.append({"label": label, "fieldtype": "Data", "fieldname": x_day, "width": 65})

		# print("[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]",days)
	return days




def get_total_days_in_month(filters: Filters) -> int:
	return monthrange(cint(filters.year), cint(filters.month))[1]


def get_data(filters: Filters, attendance_map: dict) -> list[dict]:
	employee_details, group_by_param_values = get_employee_related_details(filters)
	holiday_map = get_holiday_map(filters)
	data = []

	if filters.group_by:
		group_by_column = frappe.scrub(filters.group_by)

		for value in group_by_param_values:
			if not value:
				continue

			records = get_rows(employee_details[value], filters, holiday_map, attendance_map)

			if records:
				data.append({group_by_column: value})
				data.extend(records)
	else:
		data = get_rows(employee_details, filters, holiday_map, attendance_map)


	if filters.from_date and filters.to_date:
		start_date = datetime.datetime.strptime(filters.from_date, '%Y-%m-%d')
		end_date = datetime.datetime.strptime(filters.to_date, '%Y-%m-%d')
	else:	
		year= int(filters.get("year"))
		month = int(filters.get("month"))
		first, last = calendar.monthrange(year, month)
		# print(first, last)
		start_date = datetime.datetime(year, month, 1)
		end_date  = datetime.datetime(year, month, last)

	if filters.summarized_view:
		for rec in data:
			# frappe.log_error(
			# 	title=_("total present"),
			# 	message=rec,
			# )
			# print(",,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,",rec)
			holiday_list = frappe.get_value("Employee", rec.get("employee"), "holiday_list")
			no_of_holiday = 0
			if holiday_list:
				holiday_doc = frappe.get_doc("Holiday List", holiday_list)
				holiday_list = frappe.get_all("Holiday", filters={'parent':holiday_doc.name, 'weekly_off': 1 ,"holiday_date": ["between",[start_date, end_date]]})
				no_of_holiday = len(holiday_list)
			rec['total_weekly_off']=no_of_holiday


			count_of_leave = frappe.get_all("Leave Application", filters={'employee': rec.get("employee"), 'workflow_state':['in',['Pending With L1','Pending With L2']] ,"from_date": ['between', [start_date, end_date]],"to_date": ['between', [start_date, end_date]]})
			rec['total_leave_r_p_a']=len(count_of_leave)
			
			count_of_attendance = frappe.get_all("Attendance Request", filters={'employee': rec.get("employee"), 'workflow_state':['in',['Pending With L1','Pending With L2']],"from_date": ['between', [start_date, end_date]],"to_date": ['between', [start_date, end_date]]})
			rec['total_regula_r_p_a']=len(count_of_attendance)

			rec['actual_present_days'] = rec['total_present'] + rec['total_leaves'] + rec['total_holidays']

			rec['actual_lop'] = rec['total_absent'] + rec['total_leave_r_p_a'] + rec['total_regula_r_p_a']

			rec['total_days_check'] = rec['actual_present_days'] - rec['actual_lop']

	data = [row for row in data if row.get('employee')]

	# print("............11..................",data)				
	return data


def get_attendance_map(filters: Filters) -> dict:
	"""Returns a dictionary of employee wise attendance map as per shifts for all the days of the month like
	{
	    'employee1': {
	            'Morning Shift': {1: 'Present', 2: 'Absent', ...}
	            'Evening Shift': {1: 'Absent', 2: 'Present', ...}
	    },
	    'employee2': {
	            'Afternoon Shift': {1: 'Present', 2: 'Absent', ...}
	            'Night Shift': {1: 'Absent', 2: 'Absent', ...}
	    },
	    'employee3': {
	            None: {1: 'On Leave'}
	    }
	}
	"""
	attendance_list = get_attendance_records(filters)
	attendance_map = {}
	leave_map = {}
	# filtered_data = [entry for entry in attendance_list if entry.get('employee') == '06278']

	# # Convert the filtered data to a string and truncate if needed
	# full_data = str(filtered_data)[:5000]  # Limit to the first 5000 characters
	# frappe.log_error(title="Attendance List for Employee 06278", message=full_data)
	# print("..........................................",attendance_list)
	for d in attendance_list:
		# print(d)
		if d.status == "On Leave":
			if d.leave_type == "Leave Without Pay":
				d_status = "Leave Without Pay"
			elif d.leave_type == "Maternity Leave":
				d_status = "Maternity Leave"
			elif d.leave_type == "Maternity Leave for 3rd Child":
				d_status = "Maternity Leave"
			elif d.leave_type == "Paternity Leave":
				d_status = "Paternity Leave"
			elif d.leave_type == "Sick Leave":
				d_status = "Sick Leave"
			elif d.leave_type == "Wellness Leave":
				d_status = "Wellness Leave"
			elif d.leave_type == "Sabbatical":
				d_status = "Sabbatical"
			elif d.leave_type == "Floating Holiday":
				d_status = "Floating Holiday"
			elif d.leave_type == "Bereavement Leave":
				d_status = "Bereavement Leave"	
			else:
				d_status = "On Leave"
			leave_map.setdefault(d.employee, []).append({"l_day":d.day_of_month, "l_type": d_status,'shift':'Normal'})
			continue

		d.shift = "Normal"
		attendance_map.setdefault(d.employee, {}).setdefault(d.shift, {})

		if d.status == "On Leave":
			if d.leave_type == "Leave Without Pay":
				d_status = "Leave Without Pay"
			elif d.leave_type == "Maternity Leave":
				d_status = "Maternity Leave"
			elif d.leave_type == "Maternity Leave for 3rd Child":
				d_status = "Maternity Leave"
			elif d.leave_type == "Paternity Leave":
				d_status = "Paternity Leave"
			elif d.leave_type == "Sick Leave":
				d_status = "Sick Leave"
			elif d.leave_type == "Wellness Leave":
				d_status = "Wellness Leave"
			elif d.leave_type == "Sabbatical":
				d_status = "Sabbatical"
			elif d.leave_type == "Floating Holiday":
				d_status = "Floating Holiday"
			elif d.leave_type == "Bereavement Leave":
				d_status = "Bereavement Leave"
			else:
				d_status = "On Leave"
		else:
			d_status = d.status

		d.shift = "Normal"
		attendance_map[d.employee][d.shift][d.day_of_month] = d_status

	# leave is applicable for the entire day so all shifts should show the leave entry
	for employee, leave_days in leave_map.items():
		# no attendance records exist except leaves
		if employee not in attendance_map:
			attendance_map.setdefault(employee, {}).setdefault(d.shift, {})

		for day in leave_days:
			for shift in attendance_map[employee].keys():
				attendance_map[employee][shift][day.get("l_day")] = day.get("l_type")

	return attendance_map


def get_attendance_records(filters: Filters) -> list[dict]:
	Attendance = frappe.qb.DocType("Attendance")
	LeaveApplication = frappe.qb.DocType("Leave Application")
	query = (
		frappe.qb.from_(Attendance)
		.left_join(LeaveApplication)
		.on(
			(Attendance.leave_application  == LeaveApplication.name)
		)
		.select(
			Attendance.employee,
			(Concat_ws("-", Extract("day", Attendance.attendance_date), Extract("month", Attendance.attendance_date))).as_("day_of_month"),
			# Concat(Cast(Extract("day", Attendance.attendance_date),"CHAR"),LiteralValue(' - '), Cast(Extract("month", Attendance.attendance_date),"CHAR")).as_("day_of_month"),
			# Extract("day", Attendance.attendance_date).as_("day_of_month"),
			Attendance.status,
			Attendance.shift,
			LeaveApplication.leave_type

		)
		.where(
			(Attendance.docstatus == 1)
			# & (Attendance.company == filters.company)
			# & (Extract("month", Attendance.attendance_date) == filters.month)
			# & (Extract("year", Attendance.attendance_date) == filters.year)
		)
	)
	if filters.from_date and filters.to_date:
		query = query.where(
				(Attendance.attendance_date >= filters.from_date)
				& (Attendance.attendance_date <= filters.to_date)
			)
	else:
		query = query.where(
				(Extract("month", Attendance.attendance_date) == filters.month)
			& (Extract("year", Attendance.attendance_date) == filters.year)
			)
	

	if filters.employee:
		query = query.where(Attendance.employee == filters.employee)
	query = query.orderby(Attendance.employee, Attendance.attendance_date)	
	data = query.run(as_dict=1)
	# print("..................................$$$$$$$$$$$$$$$$$$....................................",data)
	return data
		

	

def get_employee_related_details(filters: Filters) -> tuple[dict, list]:
	"""Returns	
	1. nested dict for employee details
	2. list of values for the group by filter
	"""
	Employee = frappe.qb.DocType("Employee")
	query = (
		frappe.qb.from_(Employee)
		.select(
			Employee.name,
			Employee.employee_name,
			Employee.designation,
			Employee.grade,
			Employee.department,
			Employee.branch,
			Employee.company,
			Employee.status,
			Employee.holiday_list,
		)
		# .where(Employee.company == filters.company)
	)

	if filters.employee:
		query = query.where(Employee.name == filters.employee)

	if filters.company:
		query = query.where(Employee.company == filters.company)

	group_by = filters.group_by
	if group_by:
		group_by = group_by.lower()
		query = query.orderby(group_by)
	employee_details = query.run(as_dict=True)

	group_by_param_values = []
	emp_map = {}

	if group_by:
		for parameter, employees in groupby(employee_details, key=lambda d: d[group_by]):
			group_by_param_values.append(parameter)
			emp_map.setdefault(parameter, frappe._dict())

			for emp in employees:
				emp_map[parameter][emp.name] = emp
	else:
		for emp in employee_details:
			emp_map[emp.name] = emp

	return emp_map, group_by_param_values


def get_holiday_map(filters: Filters) -> dict[str, list[dict]]:
	"""
	Returns a dict of holidays falling in the filter month and year
	with list name as key and list of holidays as values like
	{
	        'Holiday List 1': [
	                {'day_of_month': '0' , 'weekly_off': 1},
	                {'day_of_month': '1', 'weekly_off': 0}
	        ],
	        'Holiday List 2': [
	                {'day_of_month': '0' , 'weekly_off': 1},
	                {'day_of_month': '1', 'weekly_off': 0}
	        ]
	}
	"""
	# add default holiday list too
	holiday_lists = frappe.db.get_all("Holiday List", pluck="name")
	# default_holiday_list = frappe.get_cached_value("Company", filters.company, "default_holiday_list")
	default_holiday_list = None
	holiday_lists.append(default_holiday_list)

	holiday_map = frappe._dict()
	Holiday = frappe.qb.DocType("Holiday")

	for d in holiday_lists:
		if not d:
			continue

		holidays = (
			frappe.qb.from_(Holiday)
			.select(
				# Extract("day", Holiday.holiday_date).as_("day_of_month"), 
				(Concat_ws("-", Extract("day", Holiday.holiday_date), Extract("month", Holiday.holiday_date))).as_("day_of_month"),
				
				Holiday.weekly_off)
			.where(
				(Holiday.parent == d)
				# & (Extract("month", Holiday.holiday_date) == filters.month)
				# & (Extract("year", Holiday.holiday_date) == filters.year)
			)
		)

		if filters.from_date and filters.to_date:
			holidays = holidays.where(
					(Holiday.holiday_date >= filters.from_date)
					& (Holiday.holiday_date <= filters.to_date)
				)
		else:
			holidays = holidays.where(
					(Extract("month", Holiday.holiday_date) == filters.month)
				& (Extract("year", Holiday.holiday_date) == filters.year)
				)
		# print("-----------------------Qqqqqqqqqq",holidays)

		holidays = holidays.run(as_dict=True)

		holiday_map.setdefault(d, holidays)
	# print(".............................holiday_map....................................",holiday_map)
	return holiday_map


def get_rows(employee_details: dict, filters: Filters, holiday_map: dict, attendance_map: dict) -> list[dict]:
	# print("============================================22222================================================",employee_details)
	records = []
	# default_holiday_list = frappe.get_cached_value("Company", filters.company, "default_holiday_list")

	for employee, details in employee_details.items():
		# emp_holiday_list = details.holiday_list or default_holiday_list
		emp_holiday_list = details.holiday_list

		# holidays = holiday_map.get(emp_holiday_list)


		x_holiday_list = []
		data = frappe.get_all("Version", filters={'ref_doctype': 'Employee', 'docname': employee}, fields=["*"])
		for i in data:
			chg_data = i.get("data")
			chg_data = json.loads(chg_data)
			x_data = chg_data.get("changed")
			if x_data:
				for x in x_data:
					for xx in x:
						if "holiday_list" == xx:
							x_holiday_list.append(x)
		x_holiday_list = [item for sublist in x_holiday_list for item in sublist]
		if len(x_holiday_list)== 0:
			x_holiday_list.append(frappe.get_value('Employee',employee , 'holiday_list'))

		holidays = []
		for xx in x_holiday_list:
			if holiday_map.get(xx):
				holidays = holiday_map.get(xx)
		

		if filters.summarized_view:
			attendance = get_attendance_status_for_summarized_view(employee, filters, holidays)
			if not attendance:
				continue

			leave_summary = get_leave_summary(employee, filters)
			entry_exits_summary = get_entry_exits_summary(employee, filters)

			row = {"employee": employee, "employee_name": details.employee_name, "company": details.company, "status":details.status}
			set_defaults_for_summarized_view(filters, row)
			row.update(attendance)
			row.update(leave_summary)
			row.update(entry_exits_summary)

			records.append(row)
		else:
			employee_attendance = attendance_map.get(employee)
			if not employee_attendance:
				continue

			attendance_for_employee = get_attendance_status_for_detailed_view(
				employee, filters, employee_attendance, holidays
			)
			# set employee details in the first row
			attendance_for_employee[0].update({"employee": employee, "employee_name": details.employee_name, "company": details.company,"status":details.status})

			records.extend(attendance_for_employee)

	return records


def set_defaults_for_summarized_view(filters, row):
	for entry in get_columns(filters):
		if entry.get("fieldtype") == "Float":
			row[entry.get("fieldname")] = 0.0


def get_attendance_status_for_summarized_view(employee: str, filters: Filters, holidays: list) -> dict:
	"""Returns dict of attendance status for employee like
	{'total_present': 1.5, 'total_leaves': 0.5, 'total_absent': 13.5, 'total_holidays': 8, 'unmarked_days': 5}
	"""
	
	# print("......>>>>>>>>>>>>>>>>",employee)
	summary, attendance_days = get_attendance_summary_and_days(employee, filters)
	if not any(summary.values()):
		return {}
	
	total_holidays = total_unmarked_days = 0
	
	if filters.from_date and filters.to_date:
		from_date = datetime.datetime.strptime(filters.from_date, '%Y-%m-%d')
		to_date = datetime.datetime.strptime(filters.to_date, '%Y-%m-%d')
		date_list = []
	
		current_date = from_date
		
		while current_date <= to_date:
			date_list.append(current_date)
			
			current_date += datetime.timedelta(days=1)
		# print("...............date_list.....................",date_list)
		for day in date_list:
			day1 = cstr(day.day)
			month = cstr(day.month)
			x_day = f"{day1}-{month}"

			if x_day in attendance_days:
				continue

			# frappe.log_error("if")
			x_year = f"{cstr(day.year)}-{cstr(day.month)}-{cstr(day.day)}"

			status = get_holiday_status(x_day, holidays, employee, x_year)
			if status in ["Weekly Off", "Holiday"]:
				total_holidays += 1
			elif not status:
				total_unmarked_days += 1
	else:
		# frappe.log_error("else")
		total_days = get_total_days_in_month(filters)	
			
		for day in range(1, total_days + 1):
			x_day = f"{day}-{cstr(filters.month)}"
			# x_year = f"{cstr(day.year)}-{cstr(day.month)}-{cstr(day.day)}"
			x_year = f"{cstr(filters.year)}-{cstr(filters.month)}-{day}"

			
			if x_day in attendance_days:
				continue

			status = get_holiday_status(x_day, holidays,employee,x_year)
			# print(".................status..................................",status)
			# frappe.log_error(status)
			if status in ["Weekly Off", "Holiday"]:
				total_holidays += 1
			elif not status:
				total_unmarked_days += 1

	# frappe.log_error(total_holidays)
	return {
		"total_present": summary.total_present + summary.total_half_days,
		"total_leaves": summary.total_leaves + summary.total_half_days,
		"total_absent": summary.total_absent,
		"total_holidays": total_holidays,
		"unmarked_days": total_unmarked_days,
	}
	
    

def get_attendance_summary_and_days(employee: str, filters: Filters) -> tuple[dict, list]:
	Attendance = frappe.qb.DocType("Attendance")

	present_case = (
		frappe.qb.terms.Case()
		.when(((Attendance.status == "Present") | (Attendance.status == "Work From Home")), 1)
		.else_(0)
	)
	sum_present = Sum(present_case).as_("total_present")

	absent_case = frappe.qb.terms.Case().when(Attendance.status == "Absent", 1).else_(0)
	sum_absent = Sum(absent_case).as_("total_absent")

	leave_case = frappe.qb.terms.Case().when(Attendance.status == "On Leave", 1).else_(0)
	sum_leave = Sum(leave_case).as_("total_leaves")

	half_day_case = frappe.qb.terms.Case().when(Attendance.status == "Half Day", 0.5).else_(0)
	sum_half_day = Sum(half_day_case).as_("total_half_days")
	summary = (
		frappe.qb.from_(Attendance)
		.select(
			sum_present,
			sum_absent,
			sum_leave,
			sum_half_day,
		)
		.where(
			(Attendance.docstatus == 1)
			& (Attendance.employee == employee)
			# & (Attendance.company == filters.company)
			# & (Extract("month", Attendance.attendance_date) == filters.month)
			# & (Extract("year", Attendance.attendance_date) == filters.year)
		)
	)

	if filters.from_date and filters.to_date:
		summary = summary.where(
				(Attendance.attendance_date >= filters.from_date)
				& (Attendance.attendance_date <= filters.to_date)
			)
	else:
		summary = summary.where(
				(Extract("month", Attendance.attendance_date) == filters.month)
			& (Extract("year", Attendance.attendance_date) == filters.year)
			)

	if filters.company:
		summary = summary.where(Attendance.company == filters.company)
	# print("..............;;;;;;;;;;;;;;;;;;;;;;;;.........",summary)
	summary = summary.run(as_dict=True)

	days = (
		frappe.qb.from_(Attendance)
		
		.select(
			# Extract("day", Attendance.attendance_date).as_("day_of_month")
			(Concat_ws("-", Extract("day", Attendance.attendance_date), Extract("month", Attendance.attendance_date))).as_("day_of_month"),
			)
		.distinct()
		.where(
			(Attendance.docstatus == 1)
			& (Attendance.employee == employee)
			# & (Attendance.company == filters.company)
			# & (Extract("month", Attendance.attendance_date) == filters.month)
			# & (Extract("year", Attendance.attendance_date) == filters.year)
		)
	)

	if filters.from_date and filters.to_date:
		days = days.where(
				(Attendance.attendance_date >= filters.from_date)
				& (Attendance.attendance_date <= filters.to_date)
			)
	else:
		days = days.where(
				(Extract("month", Attendance.attendance_date) == filters.month)
			& (Extract("year", Attendance.attendance_date) == filters.year)
			)

	if filters.company:
		days = days.where(Attendance.company == filters.company)
	# print("............................................................",days)	
	days = days.run(pluck=True)

	return summary[0], days


def get_attendance_status_for_detailed_view(
	employee: str, filters: Filters, employee_attendance: dict, holidays: list
) -> list[dict]:

	attendance_values = []

	# Retrieve employee's date of joining and relieving date
	emp_doc = frappe.get_doc("Employee", employee)
	date_of_joining = emp_doc.date_of_joining
	relieving_date = emp_doc.relieving_date if emp_doc.relieving_date else None


	for shift, status_dict in employee_attendance.items():
		row = {"shift": shift}
		if filters.from_date and filters.to_date:
			from_date = datetime.datetime.strptime(filters.from_date, '%Y-%m-%d').date()
			to_date = datetime.datetime.strptime(filters.to_date, '%Y-%m-%d').date()
			
			# Ensure from_date and to_date are within the employee's service period
			if from_date < date_of_joining:
				from_date = date_of_joining
			if relieving_date and to_date > relieving_date:
				to_date = relieving_date

			# Generate date list within range
			date_list = [from_date + datetime.timedelta(days=x) for x in range((to_date - from_date).days + 1)]

			for day in date_list:
				day_str = cstr(day.day)
				month_str = cstr(day.month)
				x_day = f"{day_str}-{month_str}"
				x_year = f"{day.year}-{day.month}-{day.day}"
				status = status_dict.get(x_day)

				if status is None:
					# Check if it's a holiday or weekly off
					status = get_holiday_status(x_day, holidays, employee, x_year)
					
					# If status is still None, default to "Absent" within service period
					if status is None:
						status = "Absent"

				# Use status_map to get the abbreviation (e.g., 'P' for Present, 'A' for Absent)
				abbr = status_map.get(status, "A")  # Default to "A" for "Absent"
				# print(".................................abbr....................................",abbr)
				row[cstr(x_day)] = abbr

			attendance_values.append(row)
		else:
			total_days = get_total_days_in_month(filters)
			for day in range(1, total_days + 1):
				x_day = f"{day}-{cstr(filters.month)}"
				x_year = f"{filters.year}-{filters.month}-{day}"
				current_date = datetime.date(int(filters.year), int(filters.month), day)

				# Skip processing if the current date is outside the employment period
				if current_date < date_of_joining or (relieving_date and current_date > relieving_date):
					continue

				status = status_dict.get(x_day)

				if status is None:
					# Check if it's a holiday or weekly off

					status = get_holiday_status(x_day, holidays, employee, x_year)
					
					# If status is still None, default to "Absent" within service period
					if status is None:
						status = "Absent"

				abbr = status_map.get(status, "A")  # Default to "A" for "Absent"
				# print(".................11111111..................................................",abbr)
				# print(".................222......",abbr)
				row[cstr(x_day)] = abbr

			attendance_values.append(row)
	# print("..........................attendance..........",attendance_values)
	return attendance_values


def get_holiday_status(day , holidays: list, employee=None, x_year=None) -> str:

	status = None
	if employee and x_year:
		emp_doc = frappe.get_doc("Employee", employee)
		compare_date = datetime.datetime.strptime(x_year, '%Y-%m-%d').date()
		if compare_date >= emp_doc.date_of_joining: 
			if emp_doc.relieving_date:
				if compare_date <= emp_doc.relieving_date:
					if holidays:
						for holiday in holidays:
							if day == holiday.get("day_of_month"):
								if holiday.get("weekly_off"):
									status = "Weekly Off"
								else:
									status = "Holiday"
								break
			else:
				if holidays:
						for holiday in holidays:
							if day == holiday.get("day_of_month"):
								if holiday.get("weekly_off"):
									status = "Weekly Off"
								else:
									status = "Holiday"
								break
	else:
		if holidays:
			for holiday in holidays:
				if day == holiday.get("day_of_month"):
					if holiday.get("weekly_off"):
						status = "Weekly Off"
					else:
						status = "Holiday"
					break
	return status


def get_leave_summary(employee: str, filters: Filters) -> dict[str, float]:
	"""Returns a dict of leave type and corresponding leaves taken by employee like:
	{'leave_without_pay': 1.0, 'sick_leave': 2.0}
	"""
	Attendance = frappe.qb.DocType("Attendance")
	day_case = frappe.qb.terms.Case().when(Attendance.status == "Half Day", 0.5).else_(1)
	sum_leave_days = Sum(day_case).as_("leave_days")

	leave_details = (
		frappe.qb.from_(Attendance)
		.select(Attendance.leave_type, sum_leave_days)
		.where(
			(Attendance.employee == employee)
			& (Attendance.docstatus == 1)
			# & (Attendance.company == filters.company)
			& ((Attendance.leave_type.isnotnull()) | (Attendance.leave_type != ""))
			# & (Extract("month", Attendance.attendance_date) == filters.month)
			# & (Extract("year", Attendance.attendance_date) == filters.year)
		)
		.groupby(Attendance.leave_type)
	)
	if filters.from_date and filters.to_date:
		leave_details = leave_details.where(
				(Attendance.attendance_date >= filters.from_date)
				& (Attendance.attendance_date <= filters.to_date)
			)
	else:
		leave_details = leave_details.where(
				(Extract("month", Attendance.attendance_date) == filters.month)
			& (Extract("year", Attendance.attendance_date) == filters.year)
			)

	if filters.company:
		leave_details = leave_details.where(Attendance.company == filters.company)
	leave_details = leave_details.run(as_dict=True)

	leaves = {}
	for d in leave_details:
		leave_type = frappe.scrub(d.leave_type)
		leaves[leave_type] = d.leave_days

	return leaves


def get_entry_exits_summary(employee: str, filters: Filters) -> dict[str, float]:
	"""Returns total late entries and total early exits for employee like:
	{'total_late_entries': 5, 'total_early_exits': 2}
	"""
	Attendance = frappe.qb.DocType("Attendance")

	late_entry_case = frappe.qb.terms.Case().when(Attendance.late_entry == "1", "1")
	count_late_entries = Count(late_entry_case).as_("total_late_entries")

	early_exit_case = frappe.qb.terms.Case().when(Attendance.early_exit == "1", "1")
	count_early_exits = Count(early_exit_case).as_("total_early_exits")

	entry_exits = (
		frappe.qb.from_(Attendance)
		.select(count_late_entries, count_early_exits)
		.where(
			(Attendance.docstatus == 1)
			& (Attendance.employee == employee)
			# & (Attendance.company == filters.company)
			# & (Extract("month", Attendance.attendance_date) == filters.month)
			# & (Extract("year", Attendance.attendance_date) == filters.year)
		)
	)
	if filters.from_date and filters.to_date:
		entry_exits = entry_exits.where(
				(Attendance.attendance_date >= filters.from_date)
				& (Attendance.attendance_date <= filters.to_date)
			)
	else:
		entry_exits = entry_exits.where(
				(Extract("month", Attendance.attendance_date) == filters.month)
			& (Extract("year", Attendance.attendance_date) == filters.year)
			)

	if filters.company:
		entry_exits = entry_exits.where(Attendance.company == filters.company)
	# print("...............................................................",entry_exits)
	entry_exits = entry_exits.run(as_dict=True)
	return entry_exits[0]


@frappe.whitelist()
def get_attendance_years() -> str:
	"""Returns all the years for which attendance records exist"""
	Attendance = frappe.qb.DocType("Attendance")
	year_list = (
		frappe.qb.from_(Attendance).select(Extract("year", Attendance.attendance_date).as_("year")).distinct()
	).run(as_dict=True)

	if year_list:
		year_list.sort(key=lambda d: d.year, reverse=True)
	else:
		year_list = [frappe._dict({"year": getdate().year})]

	return "\n".join(cstr(entry.year) for entry in year_list)


def get_chart_data(attendance_map: dict, filters: Filters) -> dict:
	days = get_columns_for_days(filters)
	labels = []
	absent = []
	present = []
	leave = []

	for day in days:
		labels.append(day["label"])
		total_absent_on_day = total_leaves_on_day = total_present_on_day = 0

		for __, attendance_dict in attendance_map.items():
			for __, attendance in attendance_dict.items():
				attendance_on_day = attendance.get(cint(day["fieldname"]))

				if attendance_on_day == "On Leave":
					# leave should be counted only once for the entire day
					total_leaves_on_day += 1
					break
				elif attendance_on_day == "Absent":
					total_absent_on_day += 1
				elif attendance_on_day in ["Present", "Work From Home"]:
					total_present_on_day += 1
				elif attendance_on_day == "Half Day":
					total_present_on_day += 0.5
					total_leaves_on_day += 0.5

		absent.append(total_absent_on_day)
		present.append(total_present_on_day)
		leave.append(total_leaves_on_day)

	return {
		"data": {
			"labels": labels,
			"datasets": [
				{"name": "Absent", "values": absent},
				{"name": "Present", "values": present},
				{"name": "Leave", "values": leave},
			],
		},
		"type": "line",
		"colors": ["red", "green", "blue"],
	}
