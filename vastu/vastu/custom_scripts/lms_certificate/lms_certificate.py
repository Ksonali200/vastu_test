import frappe
from frappe.utils import now, today
from frappe.utils import add_years, nowdate
from lms.lms.utils import is_certified

ignore_permissions= True

def after_insert(doc, methods):
	lms_certificate_user_permission_exists = frappe.db.exists("User Permission", {"allow": "LMS Certificate", "for_value": doc.name, "user": doc.member})
	if not lms_certificate_user_permission_exists:
		doc = frappe.get_doc(
			dict(
				doctype="User Permission",
				user=doc.member,
				allow="LMS Certificate",
				for_value=doc.name,
				is_default=0,
				applicable_for=None,
				apply_to_all_doctypes=1,
				hide_descendants=0,
			)).insert(ignore_permissions=ignore_permissions)



@frappe.whitelist()
def create_certificate(course):
	certificate = is_certified(course)

	if certificate:
		return certificate

	else:
		expires_after_yrs = int(frappe.db.get_value("LMS Course", course, "expiry"))
		expiry_date = None
		if expires_after_yrs:
			expiry_date = add_years(nowdate(), expires_after_yrs)

		default_certificate_template = frappe.db.get_value(
			"Property Setter",
			{
				"doc_type": "LMS Certificate",
				"property": "default_print_format",
			},
			"value",
		)
		lms_quiz_submission = frappe.get_all("LMS Quiz Submission", filters={'course':course, 'member':frappe.session.user})
		for i in lms_quiz_submission:
			lms_quiz_submission_doc = frappe.get_doc("LMS Quiz Submission",i.name)
			if lms_quiz_submission_doc.custom_result == 'Pass':
				certificate = frappe.get_doc(
					{
						"doctype": "LMS Certificate",
						"member": frappe.session.user,
						"course": course,
						"issue_date": nowdate(),
						"expiry_date": expiry_date,
						"template": default_certificate_template,
					}
				)
				certificate.save(ignore_permissions=True)
				return certificate
			else:
				frappe.throw("You are Fail in <b>{0}</b>".format(course))	

