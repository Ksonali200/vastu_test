import frappe

def validate(doc, method):
    empl_shift = frappe.get_value("Employee",doc.employee,"default_shift")
    doc.shift = empl_shift
    