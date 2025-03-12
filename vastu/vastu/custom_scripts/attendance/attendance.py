import frappe
import json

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
