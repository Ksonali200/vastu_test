import frappe

def validate(doc,method):
    pass
    # branch_doc = frappe.db.get_value("Job Opening", doc.job_title, "custom_zonal_branch_manager_name")
    # doc.custom_reporting_manager = branch_doc



@frappe.whitelist()
def set_functional_head():
	get_functional_heads = frappe.db.sql("""SELECT parent from `tabHas Role` where role = 'Functional Head' and parenttype = 'User' and parent != 'Administrator' """, as_dict =1)
	get_fh_list = [item.parent for item in get_functional_heads]
	return get_fh_list



@frappe.whitelist()
def set_cxo():
	get_cxo = frappe.db.sql("""SELECT parent from `tabHas Role` where role = 'CXO' and parenttype = 'User' and parent != 'Administrator' """, as_dict =1)
	get_cxo_list = [item.parent for item in get_cxo]
	return get_cxo_list



@frappe.whitelist()
def get_employee_code(user):
	emp_list = frappe.get_all("Employee" , filters={"user_id" : user})
	if len(emp_list) > 0:
		return emp_list[0].name



@frappe.whitelist()
def get_permission_query_conditions(user):
	if not user:
		user = frappe.session.user

	user_roles = frappe.get_roles(user)

	conditions = False
	
	if user != 'Administrator':
		if 'Functional Head' in user_roles and 'HR Manager' not in user_roles:
			print('111111111111111111')
			get_ja = frappe.db.sql("""SELECT name from `tabJob Applicant` where custom_functional_head = '{0}' """.format(user), as_dict=1, debug=1)
			

			if get_ja:
				ja_list = "(" + ",".join("'{0}'".format(app.get("name")) for app in get_ja) + ")"
				
				if get_ja:
					if len(get_ja) >= 1:
						print('222222222222')
						conditions = '`tabJob Applicant`.name in {0}'.format(ja_list)
					else:
						conditions = '`tabJob Applicant`.name = "00000" '
				else:
					conditions = '`tabJob Applicant`.name = "00000" '
				
				return conditions
			else:
				conditions = ' `tabJob Applicant`.name = "00000" '
				return conditions
		elif 'CXO' in user_roles and 'HR Manager' not in user_roles:
			get_ja = frappe.db.sql("""SELECT name from `tabJob Applicant` where custom_cxo = '{0}' """.format(user), as_dict=1, debug=1)
			get_ja_list = [item.name for item in get_ja]

			if get_ja:
				ja_list = "(" + ",".join("'{0}'".format(app.get("name")) for app in get_ja) + ")"
				
				if get_ja:
					if len(get_ja) >= 1:
						conditions = '`tabJob Applicant`.name in {0}'.format(ja_list)
					else:
						conditions = '`tabJob Applicant`.name = "00000" '
				else:
					conditions = '`tabJob Applicant`.name = "00000" '
				
				return conditions
			else:
				conditions = ' `tabJob Applicant`.name = "00000" '
				return conditions
		elif 'HR Manager' in user_roles:
			get_ja = frappe.db.sql("""SELECT name from `tabJob Applicant`  """.format(user), as_dict=1, debug=1)
			

			if get_ja:
				ja_list = "(" + ",".join("'{0}'".format(app.get("name")) for app in get_ja) + ")"
				
				if get_ja:
					if len(get_ja) >= 1:
						conditions = '`tabJob Applicant`.name in {0}'.format(ja_list)
						return conditions
					else:
						conditions = '`tabJob Applicant`.name = "00000" '
						return conditions
				else:
					conditions = '`tabJob Applicant`.name = "00000" '
					return conditions
			else:
				conditions = ' `tabJob Applicant`.name = "00000" '
				return conditions



@frappe.whitelist()
def set_assessment_test_button_as_per_abbreviation(designation):
	get_abbreviation = frappe.get_value("Designation",{'name':designation}, 'custom_abbreviates')
	if get_abbreviation in ['SM','OFCR','FOS']:
		print("********************")
		return 'yes'