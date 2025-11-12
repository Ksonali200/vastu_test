import frappe
import json
from datetime import datetime
from frappe.utils import getdate, add_days, date_diff, nowdate


def validate(doc, method):
    empl_shift = frappe.get_value("Employee",doc.employee,"default_shift")
    doc.shift = empl_shift
    

# @frappe.whitelist()
# def create_attendance_regularization(data):
#     if data:
#         data = json.loads(data)
#         attendance_data = data.get('attendance_data')
#         if attendance_data:
#             emp = []
#             for i in attendance_data:
#                 attendance = frappe.get_doc("Attendance", i.get('name'))
#                 if attendance.employee not in emp:
#                     dates = []
#                     for j in attendance_data:
#                         attendance_emp = frappe.get_doc("Attendance", j.get('name'))
#                         if attendance.employee == attendance_emp.employee:
#                             dates.append(attendance_emp.attendance_date)
#                             emp.append(attendance_emp.employee)

#                     attendance_request = frappe.new_doc("Attendance Request")
#                     attendance_request.employee = attendance.employee
#                     attendance_request.company = attendance.company
#                     attendance_request.from_date = min(dates)
#                     attendance_request.to_date = max(dates)
#                     attendance_request.reason = 'On Duty'
#                     attendance_request.save()

#         return 1


def has_unlimited_regularization_access(employee):
    # employee = "HR-EMP-00018"
    """Return True if employee is allowed unlimited regularization."""
    emp_abbrev = frappe.db.get_value("Employee", employee, "abbreviates")
    limit_date = getdate("2025-11-15")
    today = getdate()

    # Debug
    frappe.logger().info(
        f"[ACCESS_CHECK] Emp: {employee}, Abbrev: {emp_abbrev}, Today: {today}, Limit: {limit_date}"
    )

    if frappe.session.user == "Administrator":
        return True

    if emp_abbrev in ("FH", "RSH", "CH") and today <= limit_date:
        return True

    return False

def get_working_days(employee, from_date, to_date):
    """Return count of working days (excluding holidays) between dates for given employee."""
    from_date, to_date = getdate(from_date), getdate(to_date)
    holiday_list = frappe.db.get_value("Employee", employee, "holiday_list")
    holidays = set()

    if holiday_list:
        holiday_dates = frappe.get_all(
            "Holiday",
            filters={
                "parent": holiday_list,
                "holiday_date": ["between", [from_date, to_date]],
            },
            pluck="holiday_date",
        )
        holidays = set(holiday_dates)

    total_days = date_diff(to_date, from_date) + 1
    working_days = 0
    for i in range(total_days):
        current_day = add_days(from_date, i)
        if current_day not in holidays:
            working_days += 1
    return working_days


@frappe.whitelist()
def create_attendance_regularization(data):

    if not data:
        return

    data = json.loads(data)
    attendance_data = data.get("attendance_data")
    # return attendance_data
    if not attendance_data:
        return

    emp_processed = []

    for i in attendance_data:
        attendance = frappe.get_doc("Attendance", i.get("name"))
        employee = attendance.employee

        # Skip if already processed
        if employee in emp_processed:
            continue
        # -----------------------------
        # 🔹 Unlimited Rule (FH, RSH, CH)
        # -----------------------------
        allow_unlimited = has_unlimited_regularization_access(employee) or frappe.session.user == "Administrator"

        # -----------------------------
        # 🔹 Determine current pay cycle (16th prev month → 15th this month)
        # -----------------------------
        today = getdate()
        year, month = today.year, today.month

        if today.day < 16:
            if month == 1:
                prev_month, prev_year = 12, year - 1
            else:
                prev_month, prev_year = month - 1, year
            cycle_start = getdate(f"{prev_year}-{prev_month}-16")
            cycle_end = getdate(f"{year}-{month}-15")
        else:
            if month == 12:
                next_month, next_year = 1, year + 1
            else:
                next_month, next_year = month + 1, year
            cycle_start = getdate(f"{year}-{month}-16")
            cycle_end = getdate(f"{next_year}-{next_month}-15")

        # -----------------------------
        # 🔹 Calculate existing regularizations in current cycle
        # -----------------------------
        existing_requests = frappe.get_all(
            "Attendance Request",
            filters={
                "employee": employee,
                "from_date": ["<=", cycle_end],
                "to_date": [">=", cycle_start],
            },
            fields=["from_date", "to_date"],
        )

        total_days_used = 0
        for req in existing_requests:
            total_days_used += get_working_days(employee, req.from_date, req.to_date)

        # -----------------------------
        # 🔹 Collect attendance dates for this employee
        # -----------------------------
        dates = [
            frappe.get_value("Attendance", j.get("name"), "attendance_date")
            for j in attendance_data
            if frappe.get_value("Attendance", j.get("name"), "employee") == employee
        ]
        emp_processed.append(employee)

        sorted_dates = sorted(set(dates))

        # Block if any date is before cycle start
        if frappe.session.user != "Administrator":
            for d in sorted_dates:
                if getdate(d) < cycle_start:
                    frappe.throw(
                        f"Attendance Regularization not allowed for past pay cycles. "
                        f"Date {getdate(d).strftime('%d-%b-%Y')} is before current cycle start "
                        f"({cycle_start.strftime('%d-%b-%Y')})."
                    )

        # -----------------------------
        # 🔹 Group consecutive dates into blocks
        # -----------------------------
        blocks = []
        start = sorted_dates[0]
        prev = start

        for d in sorted_dates[1:]:
            if (getdate(d) - getdate(prev)).days == 1:
                prev = d
            else:
                blocks.append((start, prev))
                start = d
                prev = d
        blocks.append((start, prev))

        # -----------------------------
        # 🔹 Create Attendance Requests
        # -----------------------------
        for (from_date, to_date) in blocks:
            new_days = get_working_days(employee, from_date, to_date)

            # 🔹 Skip cycle restriction if Admin
            if frappe.session.user != "Administrator":
                if not (cycle_start <= from_date <= cycle_end and cycle_start <= to_date <= cycle_end):
                    frappe.throw(
                        f"Attendance Regularization not allowed for past/future pay cycles. "
                        f"Select dates within current cycle "
                        f"({cycle_start.strftime('%d-%b-%Y')} to {cycle_end.strftime('%d-%b-%Y')})."
                    )

            # 🔹 Apply 5-day rule only if not unlimited
            if not allow_unlimited and frappe.session.user != "Administrator":
                if (total_days_used + new_days) > 5:
                    frappe.throw(
                        f"{attendance.employee_name} can only regularize up to 5 working days "
                        f"between {cycle_start.strftime('%d-%b-%Y')} and {cycle_end.strftime('%d-%b-%Y')}. "
                        f"(Already used {total_days_used} working days.)"
                    )

            total_days_used += new_days

            # Create new Attendance Request
            attendance_request = frappe.new_doc("Attendance Request")
            attendance_request.employee = employee
            attendance_request.company = attendance.company
            attendance_request.from_date = from_date
            attendance_request.to_date = to_date
            attendance_request.reason = "On Duty"
            attendance_request.save()

    return 1
