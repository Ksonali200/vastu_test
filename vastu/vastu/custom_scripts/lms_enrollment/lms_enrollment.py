import frappe
from frappe.utils import now, today

ignore_permissions= True
def validate(doc, methods):
    brach_user_permission_exists = frappe.db.exists("User Permission", {"allow": "LMS Course", "for_value": doc.course, "user": doc.member})
    if not brach_user_permission_exists:
        doc = frappe.get_doc(
            dict(
                doctype="User Permission",
                user=doc.member,
                allow="LMS Course",
                for_value=doc.course,
                is_default=0,
                applicable_for=None,
                apply_to_all_doctypes=1,
                hide_descendants=0,
            )).insert(ignore_permissions=ignore_permissions)
