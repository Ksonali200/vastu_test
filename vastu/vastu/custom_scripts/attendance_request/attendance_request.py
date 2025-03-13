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