import frappe
from frappe.desk.reportview import get_match_cond
from frappe.model import db_query
def on_submit(doc,method):
    for i in doc.custom_questionnaire:
        if not i.answers:
            frappe.throw("Please Fill Custom Questionnaire")
       
        
@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_answers_filters(doctype, txt, searchfield, start, page_len, filters):
    print(filters)
    if filters.get('questions') == "I am leaving Vastu because of":
        d_query = """SELECT name from `tabExit Interview Answers` teia where teia.questions = '{questions}' """.format(**{
                'key': searchfield,
                'mcond': get_match_cond(doctype),
                'questions': filters.get('questions')
            })
        print(d_query)
        query = frappe.db.sql(d_query, {
                                    'txt': "%{}%".format(txt),
                                    '_txt': txt.replace("%", ""),
                                    'start': start,
                                    'page_len': page_len
                                })
        print(query)
        return query   
    else:   
        query = frappe.db.sql("""SELECT name from `tabExit Interview Answers` teia WHERE teia.name in ("Yes", "No")""")
        return query  