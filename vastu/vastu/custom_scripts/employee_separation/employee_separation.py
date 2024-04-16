import frappe
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc
from frappe.utils.data import today

def on_submit(doc,method):
    exit_interview = frappe.new_doc("Exit Interview")
    exit_interview.employee=doc.employee
    exit_interview.company=doc.company
    exit_interview.date=today()
    question=  frappe.get_all("Exit Interview Questions")

    for i in question:
        exit_interview.append("custom_questionnaire",{
            "questions": i.name
        })
    exit_interview.save()
    frappe.msgprint("Exit Interview Created ")
    
    

 