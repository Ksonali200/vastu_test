import frappe
from frappe.utils import add_days, flt, unique

def after_save(doc, method):
    print("1................")
    if flt(doc.percent_complete) == 100:
        print("...................2")
        employee_separation = frappe.db.exists("Employee Separation", {"project": doc.name})
        print("..........................3",employee_separation)
        seperation_doc = frappe.get_doc("Employee Separation" , employee_separation)
        emp_doc =frappe.get_doc("Employee", seperation_doc.employee) 
        print("........................4",emp_doc) 
        emp_doc.db_set("status", "Inactive")
        if emp_doc.user_id:
            print("......................5")
            user_doc = frappe.get_doc("User", emp_doc.user_id)
            user_doc.db_set("enabled", 0)
            print("..................6")
        frappe.db.commit()