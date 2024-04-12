import frappe
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc
from frappe.utils.data import today

def on_submit(doc,method):
    print(".............................................yyyyyyyyyyyy",doc.name)
    exit_interview = frappe.new_doc("Exit Interview")
    exit_interview.employee=doc.employee
    exit_interview.company=doc.company
    exit_interview.date=today()
    exit_interview.save()
    frappe.msgprint("Exit Interview Created ")
    
    

