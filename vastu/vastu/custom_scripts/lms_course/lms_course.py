import frappe
from frappe.utils import now, today



# @frappe.whitelist()
# def get_permission_query_conditions(user):
#     if not user:
#         user = frappe.session.user

#     user_roles = frappe.get_roles(user)

#     conditions = False
    
#     if user != 'Administrator':
#         if 'LMS Student' in user_roles and 'Moderator' not in user_roles:
#             print('1111111111111')
#             get_lms = frappe.db.sql("""SELECT name from `tabLMS Course` where member = '{0}' and member_type = 'Student' """.format(user), as_dict=1, debug=1)
            

#             if get_lms:
#                 lms_list = "(" + ",".join("'{0}'".format(app.get("name")) for app in get_lms) + ")"
                
#                 if get_lms:
#                     if len(lms_list) >= 1:
#                         print('11222222222222222')
#                         conditions = '`tabLMS Course`.name in {0}'.format(lms_list)
#                     else:
#                         conditions = '`tabLMS Course`.name = "00000" '
#                 else:
#                     conditions = '`tabLMS Course`.name = "00000" '
                
#                 return conditions
#             else:
#                 conditions = ' `tabLMS Course`.name = "00000" '
#                 return conditions