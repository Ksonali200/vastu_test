import frappe

from  hrms.hr.utils import validate_active_employee
from frappe.model.document import Document
import hrms




def validate(doc,method):
    atten_list = frappe.get_all("Attendance", filters={"employee":doc.employee,"attendance_date": ["between",  (doc.from_date, doc.to_date)]})
    for i in atten_list:
        atten_doc = frappe.get_doc("Attendance" , i.name)
        
        if atten_doc.status in ['Present','On Leave','Half Day','Work From Home']:
            frappe.throw("Employee {0} does not have Absent Attendance between given dates".format(doc.employee_name))



def custom_validate_active_employee(employee, method=None):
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