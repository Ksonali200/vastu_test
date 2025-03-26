import frappe
from frappe.utils import now, today

ignore_permissions= True
def validate(doc, methods):
    lms_course_user_permission_exists = frappe.db.exists("User Permission", {"allow": "LMS Course", "for_value": doc.course, "user": doc.member})
    if not lms_course_user_permission_exists:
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


def after_insert(doc, methods):
    lms_enroll_user_permission_exists = frappe.db.exists("User Permission", {"allow": "LMS Enrollment", "for_value": doc.name, "user": doc.member})
    if not lms_enroll_user_permission_exists:
        doc = frappe.get_doc(
            dict(
                doctype="User Permission",
                user=doc.member,
                allow="LMS Enrollment",
                for_value=doc.name,
                is_default=0,
                applicable_for=None,
                apply_to_all_doctypes=1,
                hide_descendants=0,
            )).insert(ignore_permissions=ignore_permissions)       



# @frappe.whitelist()
# def get_permission_query_conditions(user):
#     if not user:
#         user = frappe.session.user

#     user_roles = frappe.get_roles(user)

#     conditions = False
    
#     if user != 'Administrator':
#         if 'LMS Student' in user_roles and 'Moderator' not in user_roles and 'LMS Admin' not in user_roles:
#             print('1111111111111')
#             get_lms = frappe.db.sql("""SELECT name from `tabLMS Enrollment` where member = '{0}' and member_type = 'Student' """.format(user), as_dict=1, debug=1)
            

#             if get_lms:
#                 lms_list = "(" + ",".join("'{0}'".format(app.get("name")) for app in get_lms) + ")"
                
#                 if get_lms:
#                     if len(lms_list) >= 1:
#                         print('11222222222222222')
#                         conditions = '`tabLMS Enrollment`.name in {0}'.format(lms_list)
#                     else:
#                         conditions = '`tabLMS Enrollment`.name = "00000" '
#                 else:
#                     conditions = '`tabLMS Enrollment`.name = "00000" '
                
#                 return conditions
#             else:
#                 conditions = ' `tabLMS Enrollment`.name = "00000" '
#                 return conditions
#         elif 'LMS Admin' in user_roles:
#             get_lms = frappe.db.sql("""SELECT name from `tabLMS Enrollment` """.format(user), as_dict=1, debug=1)
            

#             if get_lms:
#                 lms_list = "(" + ",".join("'{0}'".format(app.get("name")) for app in get_lms) + ")"
                
#                 if get_lms:
#                     if len(lms_list) >= 1:
#                         print('11222222222222222')
#                         conditions = '`tabLMS Enrollment`.name in {0}'.format(lms_list)
#                     else:
#                         conditions = '`tabLMS Enrollment`.name = "00000" '
#                 else:
#                     conditions = '`tabLMS Enrollment`.name = "00000" '
                
#                 return conditions
#             else:
#                 conditions = ' `tabLMS Enrollment`.name = "00000" '
#                 return conditions
