import frappe

from datetime import datetime, timedelta
from itertools import groupby
import json
from frappe.model.document import Document
from frappe.utils import cint, create_batch, get_datetime, get_time, getdate

from erpnext.setup.doctype.employee.employee import get_holiday_list_for_employee
from erpnext.setup.doctype.holiday_list.holiday_list import is_holiday

from hrms.hr.doctype.attendance.attendance import mark_attendance
from hrms.hr.doctype.employee_checkin.employee_checkin import (
    calculate_working_hours,
    mark_attendance_and_link_log,
)
from hrms.hr.doctype.shift_assignment.shift_assignment import get_employee_shift, get_shift_details
from hrms.utils import get_date_range
from hrms.utils.holiday_list import get_holiday_dates_between


from hrms.hr.doctype.shift_type.shift_type import ShiftType

class CustomShiftType(ShiftType):
    def get_dates_for_attendance(self, employee: str) -> list[str]:
        start_date, end_date = self.get_start_and_end_dates(employee)

        # no shift assignment found, no need to process absent attendance records
        if start_date is None:
            return []

        date_range = get_date_range(start_date, end_date)

        # skip marking absent on holidays
        
        x_holiday_list =  []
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
            holiday_list = self.get_holiday_list(employee)
            x_holiday_list.append(holiday_list)

        holiday_dates = custom_get_holiday_dates_between(x_holiday_list, start_date, end_date)
        # skip dates with attendance
        marked_attendance_dates = self.get_marked_attendance_dates_between(employee, start_date, end_date)

        return sorted(set(date_range) - set(holiday_dates) - set(marked_attendance_dates))


    # def get_assigned_employees(self, from_date=None, consider_default_shift=False) -> list[str]:
    #     filters = {"shift_type": self.name, "docstatus": "1", "status": ["in",["Active","Resigned"]]}
    #     if from_date:
    #         filters["start_date"] = (">=", from_date)

    #     assigned_employees = frappe.get_all("Shift Assignment", filters=filters, pluck="employee")

    #     if consider_default_shift:
    #         default_shift_employees = self.get_employees_with_default_shift(filters)
    #         assigned_employees = set(assigned_employees + default_shift_employees)

    #     # exclude inactive employees
    #     inactive_employees = frappe.db.get_all("Employee", {"status": "Inactive"}, pluck="name")

    #     return list(set(assigned_employees) - set(inactive_employees))


    # def get_employees_with_default_shift(self, filters: dict) -> list:
    #     default_shift_employees = frappe.get_all(
    #         "Employee", filters={"default_shift": self.name, "status": ["in",["Active","Resigned"]]}, pluck="name"
    #     )

    #     if not default_shift_employees:
    #         return []

    #     # exclude employees from default shift list if any other valid shift assignment exists
    #     del filters["shift_type"]
    #     filters["employee"] = ("in", default_shift_employees)

    #     active_shift_assignments = frappe.get_all(
    #         "Shift Assignment",
    #         filters=filters,
    #         pluck="employee",
    #     )

    #     return list(set(default_shift_employees) - set(active_shift_assignments))    

def custom_get_holiday_dates_between(
    holiday_list: str,
    start_date: str,
    end_date: str,
    skip_weekly_offs: bool = False,
) -> list:
    Holiday = frappe.qb.DocType("Holiday")
    query = (
        frappe.qb.from_(Holiday)
        .select(Holiday.holiday_date)
        .where((Holiday.parent.isin(holiday_list)) & (Holiday.holiday_date.between(start_date, end_date)))
        .orderby(Holiday.holiday_date)
    )

    if skip_weekly_offs:
        query = query.where(Holiday.weekly_off == 0)

    return query.run(pluck=True)
