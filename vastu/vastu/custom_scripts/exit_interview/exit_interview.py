import frappe

def on_submit(doc,method):
    if len(doc.custom_questionnaire)<= 0:
        frappe.throw("Please Fill Questionnaires")
        