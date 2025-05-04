import frappe
import re
from datetime import *
from frappe.utils import nowdate,getdate
from frappe.desk.reportview import get_match_cond


PAN_NUMBER_PATTERN = re.compile(r"([a-zA-Z0-9]){10,10}$")
AADHAR_NUMBER_PATTERN = re.compile(r"([0-9]){12,12}$")
PHONE_NUMBER_PATTERN = re.compile(r"([0-9]){10,10}$")
IFSC_CODE_PATTERN = re.compile(r"[a-zA-Z]{4}0[a-zA-Z0-9]{6}$")

def validate(doc,method):
	validate_fields(doc)
	if doc.is_new():
		check_if_job_applicant_exist(doc)
    # branch_doc = frappe.db.get_value("Job Opening", doc.job_title, "custom_zonal_branch_manager_name")
    # doc.custom_reporting_manager = branch_doc

def validate_fields(doc):
	for data_field in doc.meta.get_data_fields():
		data = doc.get(data_field.fieldname)
		data_field_options = data_field.get("options")

		if data_field_options == "PAN":
			afs_validate_pan_number(data, throw=True)

		if data_field_options == "Aadhar":
			afs_validate_aadhar_number(data, throw=True)

		if data_field_options == "Phone":
			afs_validate_phone_mnumber(data, throw=True)		
				

					


def afs_validate_pan_number(custom_pan_card, throw=False):
	if not custom_pan_card:
		return False

	pan = custom_pan_card.strip()
	match = PAN_NUMBER_PATTERN.match(custom_pan_card)
	if not match and throw:
		frappe.throw(
			frappe._("{0} is not a valid PAN Number").format(custom_pan_card), frappe.InvalidPhoneNumberError
		)

	return bool(match)


def afs_validate_aadhar_number(custom_adhar_card_number, throw=False):
	if not custom_adhar_card_number:
		return False

	custom_adhar_card_number = custom_adhar_card_number.strip()
	match = AADHAR_NUMBER_PATTERN.match(custom_adhar_card_number)
	if not match and throw:
		frappe.throw(
			frappe._("{0} is not a valid Aadhar Number").format(custom_adhar_card_number), frappe.InvalidPhoneNumberError
		)

	return bool(match)

	
def afs_validate_phone_mnumber(phone_number,throw=False):
	if not phone_number:
		return False

	phone_number = phone_number.strip()
	match = PHONE_NUMBER_PATTERN.match(phone_number)
	if not match and throw:
		frappe.throw(
			frappe._("{0} is not a valid Phone Nuber").format(phone_number), frappe.InvalidPhoneNumberError
		)

	return bool(match)


def check_if_job_applicant_exist(doc):
	job_applicant = frappe.db.exists("Job Applicant",{"custom_adhar_card_number": doc.custom_adhar_card_number})
	if job_applicant:
		job_applicant_doc = frappe.get_doc("Job Applicant",job_applicant)
		frappe.throw("Aadhar Card Number Already existes for <b>{0}</b> Candidated".format(job_applicant_doc.applicant_name))


# @frappe.whitelist()
# def set_functional_head():
# 	get_functional_heads = frappe.db.sql("""SELECT parent from `tabHas Role` where role = 'Functional Head' and parenttype = 'User' and parent != 'Administrator' """, as_dict =1)
# 	get_fh_list = [item.parent for item in get_functional_heads]
# 	return get_fh_list



# @frappe.whitelist()
# def set_cxo():
# 	get_cxo = frappe.db.sql("""SELECT parent from `tabHas Role` where role = 'CXO' and parenttype = 'User' and parent != 'Administrator' """, as_dict =1)
# 	get_cxo_list = [item.parent for item in get_cxo]
# 	return get_cxo_list



@frappe.whitelist()
def get_employee_code(user):
	emp_list = frappe.get_all("Employee" , filters={"user_id" : user})
	if len(emp_list) > 0:
		return emp_list[0].name



# @frappe.whitelist()
# def get_permission_query_conditions(user):
# 	if not user:
# 		user = frappe.session.user

# 	user_roles = frappe.get_roles(user)

# 	conditions = False
	
# 	if user != 'Administrator':
# 		if 'Functional Head' in user_roles and 'HR Manager' not in user_roles:
# 			get_ja = frappe.db.sql("""SELECT name from `tabJob Applicant` where custom_functional_head = '{0}' """.format(user), as_dict=1, debug=1)
			

# 			if get_ja:
# 				ja_list = "(" + ",".join("'{0}'".format(app.get("name")) for app in get_ja) + ")"
				
# 				if get_ja:
# 					if len(get_ja) >= 1:
# 						conditions = '`tabJob Applicant`.name in {0}'.format(ja_list)
# 					else:
# 						conditions = '`tabJob Applicant`.name = "00000" '
# 				else:
# 					conditions = '`tabJob Applicant`.name = "00000" '
				
# 				return conditions
# 			else:
# 				conditions = ' `tabJob Applicant`.name = "00000" '
# 				return conditions
# 		elif 'CXO' in user_roles and 'HR Manager' not in user_roles:
# 			get_ja = frappe.db.sql("""SELECT name from `tabJob Applicant` where custom_cxo = '{0}' """.format(user), as_dict=1, debug=1)
# 			get_ja_list = [item.name for item in get_ja]

# 			if get_ja:
# 				ja_list = "(" + ",".join("'{0}'".format(app.get("name")) for app in get_ja) + ")"
				
# 				if get_ja:
# 					if len(get_ja) >= 1:
# 						conditions = '`tabJob Applicant`.name in {0}'.format(ja_list)
# 					else:
# 						conditions = '`tabJob Applicant`.name = "00000" '
# 				else:
# 					conditions = '`tabJob Applicant`.name = "00000" '
				
# 				return conditions
# 			else:
# 				conditions = ' `tabJob Applicant`.name = "00000" '
# 				return conditions
# 		elif 'HR Manager' in user_roles:
# 			get_ja = frappe.db.sql("""SELECT name from `tabJob Applicant`  """.format(user), as_dict=1, debug=1)
			

# 			if get_ja:
# 				ja_list = "(" + ",".join("'{0}'".format(app.get("name")) for app in get_ja) + ")"
				
# 				if get_ja:
# 					if len(get_ja) >= 1:
# 						conditions = '`tabJob Applicant`.name in {0}'.format(ja_list)
# 						return conditions
# 					else:
# 						conditions = '`tabJob Applicant`.name = "00000" '
# 						return conditions
# 				else:
# 					conditions = '`tabJob Applicant`.name = "00000" '
# 					return conditions
# 			else:
# 				conditions = ' `tabJob Applicant`.name = "00000" '
# 				return conditions



# @frappe.whitelist()
# def set_assessment_test_button_as_per_abbreviation(designation, job_applicant):
# 	get_abbreviation = frappe.get_value("Designation",{'name':designation}, 'custom_abbreviates')
# 	if get_abbreviation in ['SM','OFCR','FOS']:
# 		return 'yes'

@frappe.whitelist()
def set_hr_manager_details(custom_branchcost_center):
	print(".......")
	branch_doc = frappe.get_doc("Branch",custom_branchcost_center)
	x = []
	for i in branch_doc.custom_entity_manager:
		x.append(i.manager)
		x.append(i.manager_name)
		x.append(i.company_email)
	return x	


@frappe.whitelist()
def calculate_age_of_employee(custom_date_of_birth):
	try:
		if custom_date_of_birth != None:
			todays_datetime = datetime.now()
			start_date = todays_datetime.date()
			difference  = start_date - getdate(custom_date_of_birth)
			years = int((difference.days + difference.seconds/86400)/365.2425)
			custom_age_in_years = "{0}".format(years)
			return custom_age_in_years
	except Exception as e:
		frappe.error_log(e)



@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def role_wise_users(doctype, txt, searchfield, start, page_len, filters, as_dict=False):
    
	users = frappe.db.sql("""
				SELECT DISTINCT usr.name ,usr.full_name 
				FROM tabUser usr
				INNER JOIN `tabHas Role` role
				ON usr.name = role.parent
				where role.role ='{role}' AND role.parenttype='{parenttype}' AND usr.enabled = 1 AND usr.full_name like %(txt)s
				LIMIT %(start)s, %(page_len)s
			""".format(**{
				'key': searchfield,
				'mcond': get_match_cond(doctype),
				'role': filters.get('role'),
				'parenttype': "User",	
			}), {
						'txt': "%{}%".format(txt),
						'_txt': txt.replace("%", ""),
						'start': start,
						'page_len': page_len
							})


	return users











	
























