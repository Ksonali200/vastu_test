import frappe
from frappe.model.naming import make_autoname

def validate(doc,method):
    if not doc.job_code:
        prefix = "JD.#####"
        x = make_autoname(prefix)
        doc.job_code = x



    
    