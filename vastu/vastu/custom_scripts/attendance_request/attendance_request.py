import frappe

# from  hrms.hr.utils import validate_active_employee
from frappe.model.document import Document
import hrms

from hrms.hr.doctype.attendance_request.attendance_request import AttendanceRequest
from erpnext.setup.doctype.employee.employee import is_holiday
from erpnext.setup.doctype.employee.employee import get_holiday_list_for_employee
from frappe.utils import add_days, date_diff, format_date, get_link_to_form, getdate
from hrms.hr.utils import validate_active_employee, validate_dates
from frappe import _
import json
from frappe.utils import (
    add_days,
    cint,
    cstr,
    date_diff,
    flt,
    formatdate,
    get_fullname,
    get_link_to_form,
    getdate,
    nowdate,
)

class CustomAttendanceRequest(AttendanceRequest):

    def validate(self):
        frappe.log_error("........1.........","........2...........")
        # validate_active_employee(self.employee)
        frappe.log_error("........3.........","........4...........")
        validate_dates(self, self.from_date, self.to_date, False)
        self.validate_half_day()
        self.validate_request_overlap()
        # if hr_setting.five_days_regularization:
        self.validate_future_dates()
        self.validate_current_cycle_limit()


    def should_mark_attendance(self, attendance_date: str) -> bool:
        # Check if attendance_date is a holiday
        x_holiday_list =  []
        data = frappe.get_all("Version", filters={'ref_doctype': 'Employee', 'docname': self.employee}, fields=["*"])
        for i in data:
            chg_data = i.get("data")
            chg_data = json.loads(chg_data)
            if 'changed' in chg_data:
                x_data = chg_data.get("changed")
                if x_data:
                    for x in x_data:
                        for xx in x:
                            if "holiday_list" == xx:
                                x_holiday_list.append(x)
        
        x_holiday_list = [item for sublist in x_holiday_list for item in sublist]
        if len(x_holiday_list)== 0:
            holiday_list = get_holiday_list_for_employee(self.employee)
            x_holiday_list.append(holiday_list)

        # if not holiday_list:
        # 	return []

        filters = {"parent": ['in', x_holiday_list], "holiday_date": ("between", [self.from_date, self.to_date])}

        # if only_non_weekly:
        # filters["weekly_off"] = False

        holidays = frappe.get_all(
            "Holiday", fields=["description", "holiday_date"], filters=filters, order_by="holiday_date"
        )
        x = [cstr(h.holiday_date) for h in holidays]
        # return [cstr(h.holiday_date) for h in holidays]
        
        if not self.include_holidays and is_holiday(self.employee, attendance_date):
            frappe.msgprint(
                _("Attendance not submitted for {0} as it is a Holiday.").format(
                    frappe.bold(format_date(attendance_date))
                )
            )
            return False
        attendance_dates = attendance_date.strftime("%Y-%m-%d")
        if attendance_dates in x:
            frappe.msgprint(
                _("Attendance not submitted for {0} as it is a Holiday.").format(
                    frappe.bold(format_date(attendance_date))
                )
            )
            return False

        # Check if employee is on leave
        if self.has_leave_record(attendance_date):
            frappe.msgprint(
                _("Attendance not submitted for {0} as {1} is on leave.").format(
                    frappe.bold(format_date(attendance_date)), frappe.bold(self.employee)
                )
            )
            return False

        return True

    def has_leave_record(self, attendance_date: str) -> str | None:
        return frappe.db.exists(
            "Leave Application",
            {
                "employee": self.employee,
                "docstatus": 1,
                "from_date": ("<=", attendance_date),
                "to_date": (">=", attendance_date),
                "status": "Approved",
            },
        )    
    

    def validate_future_dates(self):
        """Disallow future from/to dates"""
        today = getdate(nowdate())
        if getdate(self.from_date) > today or getdate(self.to_date) > today:
            frappe.throw("You cannot apply for future dates in Attendance Request.")

    def validate_current_cycle_limit(self):
        # frappe.throw("Entry")
        """Limit regularization to max 5 working days in current pay cycle"""
        from_date = getdate(self.from_date)
        to_date = getdate(self.to_date)
        today = getdate(nowdate())
        employee = self.employee

        # --- Define current pay cycle (16th → 15th)
        year, month = today.year, today.month
        if today.day < 16:
            # Previous month cycle
            if month == 1:
                prev_month, prev_year = 12, year - 1
            else:
                prev_month, prev_year = month - 1, year
            cycle_start = getdate(f"{prev_year}-{prev_month}-16")
            cycle_end = getdate(f"{year}-{month}-15")
        else:
            # Current month cycle
            if month == 12:
                next_month, next_year = 1, year + 1
            else:
                next_month, next_year = month + 1, year
            cycle_start = getdate(f"{year}-{month}-16")
            cycle_end = getdate(f"{next_year}-{next_month}-15")
        # frappe.throw(f"{cycle_start} snd {cycle_end}")

        # ✅ Step 1: Direct validation for past/future cycle dates
        if from_date < cycle_start and frappe.session.user != "Administrator":
            frappe.throw(
                f"Attendance Regularization is not allowed for past pay cycles. "
                f"Selected From Date ({from_date.strftime('%d-%b-%Y')}) is before the current cycle start "
                f"({cycle_start.strftime('%d-%b-%Y')})."
            )

        if to_date > cycle_end and frappe.session.user != "Administrator":
            frappe.throw(
                f"Attendance Regularization cannot be submitted for future cycles. "
                f"Selected To Date ({to_date.strftime('%d-%b-%Y')}) is beyond the current cycle end "
                f"({cycle_end.strftime('%d-%b-%Y')})."
            )

        # ✅ Administrator bypasses all limits and date rules
        if frappe.session.user == "Administrator":
            return

        # --- Step 2: Check if employee has unlimited access
        emp_abbrev = frappe.db.get_value("Employee", employee, "abbreviates")
        limit_date = getdate("2025-11-15")

        # --- Employees with abbreviations FH, RSH, CH get unlimited until 15-Nov-2025
        if emp_abbrev in ("FH", "RSH", "CH") and today <= limit_date:
            return  # ✅ Skip the 5-day limit check

        # --- Get all existing attendance requests in this cycle for same employee
        existing_requests = frappe.get_all(
            "Attendance Request",
            filters={
                "employee": employee,
                "from_date": ["<=", cycle_end],
                "to_date": [">=", cycle_start],
                "name": ["!=", self.name],  # exclude current doc
            },
            fields=["from_date", "to_date"],
        )
        # frappe.throw(f"{existing_requests}")
        # --- Calculate already used working days
        total_days_used = 0
        for req in existing_requests:
            total_days_used += self.get_working_days(employee, req.from_date, req.to_date)

        # --- New request working days
        new_days = self.get_working_days(employee, from_date, to_date)
        # frappe.throw(f"{total_days_used} and new days {new_days}")
        # --- Enforce max 5 days limit
        if (total_days_used + new_days) > 5:
            frappe.throw(
                f"{self.employee_name} can regularize up to 5 working days only in the current pay cycle "
                f"({cycle_start.strftime('%d-%b-%Y')} to {cycle_end.strftime('%d-%b-%Y')}). "
                f"Already used: {total_days_used} working days."
            )

    def get_working_days(self, employee, from_date, to_date):
        """Return working days excluding holidays for given employee"""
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
        working_days = sum(1 for i in range(total_days)
                           if add_days(from_date, i) not in holidays)
        return working_days



def validate(doc,method):
    atten_list = frappe.get_all("Attendance", filters={"employee":doc.employee,"attendance_date": ["between",  (doc.from_date, doc.to_date)]})
    for i in atten_list:
        atten_doc = frappe.get_doc("Attendance" , i.name)
        
        if atten_doc.status in ['Present','On Leave','Half Day','Work From Home']:
            frappe.throw("Employee {0} does not have Absent Attendance between given dates".format(doc.employee_name))






def custom_validate_active_employee(employee, method=None):
    print("..........................................2...")
    if isinstance(employee, dict | Document):
        employee = employee.get("employee")

    # if employee and frappe.db.get_value("Employee", employee, "status") == "Inactive":
    # 	frappe.throw(
    # 		_("Transactions cannot be created for an Inactive Employee {0}.").format(
    # 			get_link_to_form("Employee", employee)
    # 		),
    # 		InactiveEmployeeStatusError,
    # 	)
hrms.hr.utils.validate_active_employee = custom_validate_active_employee