import frappe
from frappe.utils import now, today
from lms.lms.utils import get_course_progress

def after_insert(doc, method):
    lms_ennroll_list = frappe.get_all("LMS Enrollment", filters={'course': doc.course, 'member': doc.member})
    print("..............1.............")
    for i in lms_ennroll_list:
        print("............2..................")
        lms_ennroll_doc = frappe.get_doc("LMS Enrollment", i.name)
        print("............3..................")
        get_progres = get_course_progress(doc.course)
        print("..............4......................")

        # lms_quiz_submission_list = frappe.get_all("LMS Quiz Submission", filters={'member': doc.member , 'course': doc.course})
        # print("..............11........",lms_quiz_submission_list)
        # for j in lms_quiz_submission_list:
        #     lms_quiz_submission_doc = frappe.get_doc("LMS Quiz Submission" , j.name)
        #     print(".........------------=============================......",lms_quiz_submission_doc)

        if get_progres == 100:
            print("............5..............",get_progres)
            lms_ennroll_doc.db_set('custom_end_date', now())
            print("...........6.......................",lms_ennroll_doc.custom_end_date)
            frappe.db.commit()
            print("...................7.................")
