import frappe
from frappe.utils import now, today



@frappe.whitelist()
def get_permission_query_conditions(user):
	print('**************************************')
	if not user:
		user = frappe.session.user

	user_roles = frappe.get_roles(user)

	conditions = False
	if user != 'Administrator':
		print('********************')
		if 'LMS Student' in user_roles and 'Moderator' not in user_roles and 'LMS Admin' not in user_roles:
			get_lms = frappe.db.sql("""SELECT name from `tabLMS Certificate` where member = '{0}' """.format(user), as_dict=1, debug=1)
			if get_lms:
				lms_list = "(" + ",".join("'{0}'".format(app.get("name")) for app in get_lms) + ")"
				if get_lms:
					if len(lms_list) >= 1:
						print('222222222222222')
						conditions = '`tabLMS Certificate`.name in {0}'.format(lms_list)
					else:
						print('333333333333333')
						conditions = '`tabLMS Certificate`.name = "00000" '
				else:
					conditions = '`tabLMS Certificate`.name = "00000" '

				return conditions
			else:
				print('44444444444444')
				conditions = ' `tabLMS Certificate`.name = "00000" '
				return conditions
		elif 'LMS Admin' in user_roles:
			get_lms = frappe.db.sql("""SELECT name from `tabLMS Certificate` """.format(user), as_dict=1, debug=1)
			if get_lms:
				lms_list = "(" + ",".join("'{0}'".format(app.get("name")) for app in get_lms) + ")"
				if get_lms:
					if len(lms_list) >= 1:
						print('222222222222222')
						conditions = '`tabLMS Certificate`.name in {0}'.format(lms_list)
					else:
						print('333333333333333')
						conditions = '`tabLMS Certificate`.name = "00000" '
				else:
					conditions = '`tabLMS Certificate`.name = "00000" '

				return conditions
			else:
				print('44444444444444')
				conditions = ' `tabLMS Certificate`.name = "00000" '
				return conditions
