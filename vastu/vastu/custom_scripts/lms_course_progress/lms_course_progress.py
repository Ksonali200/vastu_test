import frappe
from frappe.utils import now, today
from lms.lms.utils import get_course_progress

def after_insert(doc, method):
    lms_ennroll_list = frappe.get_all("LMS Enrollment", filters={'course': doc.course, 'member': doc.member})
    # print("..............1111   ")
    for i in lms_ennroll_list:
        # print("............22222")
        lms_ennroll_doc = frappe.get_doc("LMS Enrollment", i.name)
        # print("............3333")
        get_progres = get_course_progress(doc.course)
        # print("..............44444")

        # lms_quiz_submission_list = frappe.get_all("LMS Quiz Submission", filters={'member': doc.member , 'course': doc.course})
        # print("..............11........",lms_quiz_submission_list)
        # for j in lms_quiz_submission_list:
        #     lms_quiz_submission_doc = frappe.get_doc("LMS Quiz Submission" , j.name)
        #     print(".........------------=============================......",lms_quiz_submission_doc)

        if get_progres == 100:
            # print("............55555")
            lms_ennroll_doc.db_set('custom_end_date', now())
            # print("...........6666666")
            frappe.db.commit()
