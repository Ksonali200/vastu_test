import frappe

def validate(doc,method):
    atten_list = frappe.get_all("Attendance", filters={"employee":doc.employee,"attendance_date": ["between",  (doc.from_date, doc.to_date)]})
    for i in atten_list:
        atten_doc = frappe.get_doc("Attendance" , i.name)
        
        if atten_doc.status in ['Present','On Leave','Half Day','Work From Home']:
            frappe.throw("Employee {0} does not have Absent Attendance between given dates".format(doc.employee_name))

