import frappe
from lms.lms.utils import get_course_progress
from frappe.utils import now, today

def validate(doc, methods):
    if doc.passing_percentage <= doc.percentage:
        doc.db_set("custom_result", "Pass")
    else:
        doc.db_set("custom_result", "Fail")



def after_insert(doc, method):
    lms_ennroll_list = frappe.get_all("LMS Enrollment", filters={'course': doc.course, 'member': doc.member})
    # print("..............1111   ")
    for i in lms_ennroll_list:
        # print("............22222")
        lms_ennroll_doc = frappe.get_doc("LMS Enrollment", i.name)
        # print("............3333")
        get_progres = get_course_progress(doc.course)
        # print("..............44444")
        frappe.db.set_value("LMS Enrollment", i.name, "progress", get_progres)


        if get_progres == 100:
            # print("............55555")
            lms_ennroll_doc.db_set('custom_end_date', now())
            # print("...........6666666")
            frappe.db.commit()
