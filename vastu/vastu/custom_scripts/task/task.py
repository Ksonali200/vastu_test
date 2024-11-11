import frappe
from frappe.utils import add_days, flt, unique


def validate_status(doc,method):
    projet_doc = frappe.get_doc("Project", doc.project)
    if flt(projet_doc.percent_complete) == 100:
        employee_separation = frappe.db.exists("Employee Separation", {"project": projet_doc.name})
        seperation_doc = frappe.get_doc("Employee Separation" , employee_separation)
        emp_doc =frappe.get_doc("Employee", seperation_doc.employee) 
        emp_doc.db_set("status", "Inactive")
        if emp_doc.user_id:
            user_doc = frappe.get_doc("User", emp_doc.user_id)
            user_doc.db_set("enabled", 0)
        frappe.db.commit()