import frappe
import json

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




@frappe.whitelist()
def create_attendance_regularization(data):
    import json
    from datetime import datetime
    from frappe.utils import getdate, add_days, date_diff

    if not data:
        return

    data = json.loads(data)
    attendance_data = data.get("attendance_data")
    # return attendance_data
    if not attendance_data:
        return

    emp_processed = []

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

    for i in attendance_data:
        attendance = frappe.get_doc("Attendance", i.get("name"))
        employee = attendance.employee

        if employee in emp_processed:
            continue

        # --- Determine current cycle (16th prev month → 15th this month)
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

        # --- Get existing attendance requests for employee within current cycle (by date range, not creation)
        existing_requests = frappe.get_all(
            "Attendance Request",
            filters={
                "employee": employee,
                "from_date": ["<=", cycle_end],
                "to_date": [">=", cycle_start],
            },
            fields=["from_date", "to_date"],
        )

        # --- Calculate total working days already regularized in this pay cycle
        total_days_used = 0
        for req in existing_requests:
            total_days_used += get_working_days(employee, req.from_date, req.to_date)
        # frappe.throw(f"total_days_used : {total_days_used}")
        # --- Get employee abbreviation and unlimited rule
        emp_abbrev = frappe.db.get_value("Employee", employee, "abbreviates")
        limit_date = getdate("2025-11-15")
        allow_unlimited = today <= limit_date and emp_abbrev in ("FH", "RSH", "CH")

        # --- Collect all attendance dates for same employee
        dates = [
            frappe.get_value("Attendance", j.get("name"), "attendance_date")
            for j in attendance_data
            if frappe.get_value("Attendance", j.get("name"), "employee") == employee
        ]
        emp_processed.append(employee)

        sorted_dates = sorted(set(dates))
        # ✅ New check: block if any date is before current cycle start
        for d in sorted_dates:
            if getdate(d) < cycle_start:
                frappe.throw(
                    f"Attendance Regularization is not allowed for past pay cycles. "
                    f"Date {getdate(d).strftime('%d-%b-%Y')} is before the current cycle start "
                    f"({cycle_start.strftime('%d-%b-%Y')})."
                )

        blocks = []
        start = sorted_dates[0]
        prev = start

        for d in sorted_dates[1:]:
            if (getdate(d) - getdate(prev)).days == 1:
                # consecutive day — continue block
                prev = d
            else:
                # gap found — close current block
                blocks.append((start, prev))
                start = d
                prev = d
        # append last block
        blocks.append((start, prev))

        # --- Create Attendance Requests for each date block
        for (from_date, to_date) in blocks:
            new_days = get_working_days(employee, from_date, to_date)

            if frappe.session.user == "Administrator":
                pass
            
            # Check if this block falls in current cycle
            elif (to_date >= cycle_start) and (from_date <= cycle_end):
                # Within current cycle → enforce 5-day limit
                if not allow_unlimited and (total_days_used + new_days) > 5:
                    frappe.throw(
                        f"{attendance.employee_name} can only regularize up to 5 working days "
                        f"between {cycle_start.strftime('%d-%b-%Y')} and {cycle_end.strftime('%d-%b-%Y')}. "
                        f"(Already used {total_days_used} working days.)"
                    )

                total_days_used += new_days
            else:
                # ❌ Past cycle — not allowed anymore
                frappe.throw(
                    f"Attendance Regularization is not allowed for past pay cycles. "
                    f"Please select dates within the current cycle "
                    f"({cycle_start.strftime('%d-%b-%Y')} to {cycle_end.strftime('%d-%b-%Y')})."
                )
                # pass

            # Create Attendance Request
            attendance_request = frappe.new_doc("Attendance Request")
            attendance_request.employee = employee
            attendance_request.company = attendance.company
            attendance_request.from_date = from_date
            attendance_request.to_date = to_date
            attendance_request.reason = "On Duty"
            attendance_request.save()


    return 1
