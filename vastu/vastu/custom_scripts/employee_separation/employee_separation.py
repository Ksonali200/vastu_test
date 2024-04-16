import frappe
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc
from frappe.utils.data import today

def on_submit(doc,method):
    exit_interview = frappe.new_doc("Exit Interview")
    exit_interview.employee=doc.employee
    exit_interview.company=doc.company
    exit_interview.date=today()

    # question=  ['I enjoyed working at Vastu',
    #             'I was clear what I need to do to perform my job',
    #             'I was performing well in my Job at Vastu the last 6 months',
    #             'My Manager was supportive and motivated me to do my job well.',
    #             'I was happy with my compensation',
    #             'My Team Members were helpful and supportive',
    #             'I am happy to re join the company',
    #             'I am leaving Vastu because of',
    #         ]
    # for i in question:
    #     exit_interview.append("custom_questionnaire",{
    #         "questions": i
    #     })
    exit_interview.save()
    frappe.msgprint("Exit Interview Created ")
    
    

 