import frappe
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc
from frappe.utils.data import today

def on_submit(doc,method):

    emp_doc = frappe.get_doc("Employee", doc.employee)
    exit_interview = frappe.new_doc("Exit Interview")
    exit_interview.employee=doc.employee
    exit_interview.company=doc.company
    exit_interview.department=emp_doc.department
    exit_interview.company=doc.company
    exit_interview.designation=emp_doc.designation
    exit_interview.custom_reports_to=emp_doc.reports_to
    exit_interview.relieving_date=emp_doc.relieving_date
    exit_interview.date_of_joining=emp_doc.date_of_joining
    exit_interview.custom_employee_separations=doc.name
    exit_interview.date=today()
    question=  frappe.get_all("Exit Interview Questions")
    for i in question:
        exit_interview.append("custom_questionnaire",{
            "questions": i.name
        })
    exit_interview.save()
    frappe.msgprint("Exit Interview Created ")
    
# def on_update_after_submit(doc,method):
#     if doc.boarding_status =="Completed":
#         emp_doc =frappe.get_doc("Employee", doc.employee)  
#         emp_doc.db_set("status", "Inactive")
#         if emp_doc.user_id:
#             user_doc = frappe.get_doc("User", emp_doc.user_id)
#             user_doc.db_set("enabled", 0)
#         frappe.db.commit()
    

@frappe.whitelist()
def fetch_task_status(doc_name):
	if frappe.db.exists("Employee Separation", {"name":doc_name}):
		doc = frappe.get_doc("Employee Separation", doc_name)
		if doc.activities:
			for i in doc.activities:
				task_status=frappe.get_value("Task", i.task,"Status")
				i.db_set("custom_status",task_status)
				frappe.db.commit()
				

@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def filter_employee(doctype, txt, searchfield, start, page_len, filters):
	return frappe.db.sql("""Select employee, employee_name from `tabEmployee Resignation` where workflow_state = 'Submitted' GROUP BY employee""")
	
