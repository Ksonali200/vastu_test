import frappe
import json
from hrms.hr.doctype.attendance.attendance import Attendance

class CustomAttendance(Attendance):

    def validate(self):
        from erpnext.controllers.status_updater import validate_status

        validate_status(self.status, ["Present", "Absent", "On Leave", "Half Day", "Work From Home"])
        # validate_active_employee(self.employee)
        self.validate_attendance_date()
        self.validate_duplicate_record()
        self.validate_overlapping_shift_attendance()
        self.validate_employee_status()
        self.check_leave_record()




def validate(doc, method):
    empl_shift = frappe.get_value("Employee",doc.employee,"default_shift")
    doc.shift = empl_shift
    

@frappe.whitelist()
def create_attendance_regularization(data):
    if data:
        data = json.loads(data)
        attendance_data = data.get('attendance_data')
        if attendance_data:
            emp = []
            for i in attendance_data:
                attendance = frappe.get_doc("Attendance", i.get('name'))
                if attendance.employee not in emp:
                    dates = []
                    for j in attendance_data:
                        attendance_emp = frappe.get_doc("Attendance", j.get('name'))
                        if attendance.employee == attendance_emp.employee:
                            dates.append(attendance_emp.attendance_date)
                            emp.append(attendance_emp.employee)

                    attendance_request = frappe.new_doc("Attendance Request")
                    attendance_request.employee = attendance.employee
                    attendance_request.company = attendance.company
                    attendance_request.from_date = min(dates)
                    attendance_request.to_date = max(dates)
                    attendance_request.reason = 'On Duty'
                    attendance_request.save()

        return 1
