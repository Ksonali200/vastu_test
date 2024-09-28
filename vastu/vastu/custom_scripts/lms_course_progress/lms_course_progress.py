import frappe
from frappe.utils import now, today
from lms.lms.utils import get_course_progress

def after_insert(doc, method):
    lms_ennroll_list = frappe.get_all("LMS Enrollment", filters={'course': doc.course, 'member': doc.member})
    for i in lms_ennroll_list:
        lms_ennroll_doc = frappe.get_doc("LMS Enrollment", i.name)
        get_progres = get_course_progress(doc.course)
        if get_progres == 100:
            lms_ennroll_doc.db_set('custom_end_date', now())
            frappe.db.commit()