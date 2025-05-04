import frappe
from frappe.utils import now, today
from frappe.utils import (
	add_months,
	cint,
	cstr,
	flt,
	fmt_money,
	format_date,
	get_datetime,
	getdate,
	validate_phone_number,
	ceil,
)
from lms.lms.utils import get_course_progress
from lms.lms.utils import get_lessons


def get_course_progress(course, member=None):
    """Returns the course progress of the session user"""
    lesson_count = get_lessons(course, get_details=False)
    if not lesson_count:
        return 0
        

    quiz_lesson_count = frappe.get_all("Course Lesson",filters={'course':course,'quiz_id':['is','set']})
    lesson_count =  lesson_count + len(quiz_lesson_count)

    completed_lessons = frappe.db.count(
        "LMS Course Progress",
        {"course": course, "owner": member or frappe.session.user, "status": "Complete"},
    )
    precision = cint(frappe.db.get_default("float_precision")) or 3

    return flt(((completed_lessons / lesson_count) * 100), precision)


def after_insert(doc, method):
    lms_ennroll_list = frappe.get_all("LMS Enrollment", filters={'course': doc.course, 'member': doc.member})
    for i in lms_ennroll_list:
        lms_ennroll_doc = frappe.get_doc("LMS Enrollment", i.name)
        get_progres = get_course_progress(doc.course)

       