import frappe
from frappe.desk.reportview import get_match_cond
from frappe.model import db_query
from frappe.utils import today

def on_submit(doc,method):
    for i in doc.custom_questionnaire:
        if not i.answers:
            frappe.throw("Please Fill Custom Questionnaire")
    
    
    emp_sep_doc = frappe.get_doc("Employee Separation", doc.custom_employee_separations)
    for j in emp_sep_doc.activities:
        if j.custom_is_exit_interview == 1:
            task_doc = frappe.get_doc("Task", j.task)
            task_doc.db_set("status", "Completed")
            task_doc.db_set("completed_on", today())
            frappe.db.commit()

    
     




@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_answers_filters(doctype, txt, searchfield, start, page_len, filters):
    if filters.get('questions') == "I am leaving Vastu because of":
        d_query = """SELECT name from `tabExit Interview Answers` teia where teia.questions = '{questions}' """.format(**{
                'key': searchfield,
                'mcond': get_match_cond(doctype),
                'questions': filters.get('questions')
            })
        query = frappe.db.sql(d_query, {
                                    'txt': "%{}%".format(txt),
                                    '_txt': txt.replace("%", ""),
                                    'start': start,
                                    'page_len': page_len
                                })
        return query   
    else:   
        query = frappe.db.sql("""SELECT name from `tabExit Interview Answers` teia WHERE teia.name in ("Yes", "No")""")
        return query  