import frappe

def validate(doc, method):
    atendace_list = frappe.get_all("Attendance" ,filters={"shift": ["is", "not set"],},fields=["*"])
    for i in atendace_list:
        empl_shift = frappe.get_value("Employee",i.employee,"default_shift")
        frappe.db.set_value("Attendance", i.name, "shift", empl_shift, update_modified=False)
    frappe.db.commit()