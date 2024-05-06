import frappe
from frappe.model.document import Document
from frappe.utils import nowdate,getdate
from frappe.utils import add_months,add_days
from frappe.desk.form.utils import  add_comment
from frappe.utils.password import update_password
from frappe.utils import getdate, get_datetime, flt, nowdate, cstr, today



def on_update_after_submit(doc,method):
	print("--------------------------------")
	if doc.status == "Back Out":
		print(".......status.........",doc.status)

		user_doc = frappe.get_doc("User", doc.get('applicant_email'))
		print(".......user_doc.........",user_doc)

		user_doc.db_set("enabled", 0)
		print(".......enabled.........",user_doc.db_set("enabled", 0))

def before_submit(doc,method):
	try:
		if doc and doc.status=="Accepted":
			user_doc = create_user(doc)
			if user_doc:
				doc.db_set("applicant_user",  user_doc.get('name'))
				doc.db_set("applicant_pass", doc.new_pass)
				# doc.applicant_user = user_doc.get('name')
				# doc.applicant_pass = doc.new_pass
				# doc.save()
				frappe.db.commit()
	except Exception as e:
		frappe.log_error(e)
	
@frappe.whitelist()
def create_user(doc):
	try:
		if not frappe.db.exists("User", doc.get('applicant_email')):
			
			name = doc.get('applicant_name').split(" ")[0]

			doc.new_pass = name+'*'+ str(getdate(doc.get('offer_date')).day) +'#'

			user_doc = frappe.new_doc("User")
			user_doc.email = doc.get('applicant_email')
			user_doc.first_name = doc.get('applicant_name')
			user_doc.send_welcome_email = 0
			user_doc.document_follow_notify = 0
			dates =  str(getdate(doc.get('offer_date')).day) + str(getdate(doc.get('offer_date')).month)
			user_doc.username = str(name)+ str(dates)
			user_doc.document_follow_frequency = "Hourly"
			user_doc.user_type ='System User'
			user_doc.module_profile = 'Pre Joining'
			user_doc.append('roles', {"doctype": "Has Role", "role": "Applicant"})
			user_doc.insert(ignore_permissions=True)
			update_password(user=user_doc.name, pwd=doc.new_pass)

			return user_doc
	except Exception as e:
		frappe.log_error(e)



@frappe.whitelist()
def salary_calculator(custom_ctc_per_annum, custom_state):
	print('*************************', custom_ctc_per_annum, custom_state)
	salary_calculator_dict = {}
	if custom_state == 'Maharashtra':
		custom_basic_per_annum = (int(custom_ctc_per_annum))*(40/100) 
		custom_basic = int(custom_basic_per_annum)/12
		custom_hra_per_annum = (int(custom_ctc_per_annum))*(50/100)
		custom_hra = int(custom_hra_per_annum)/12
		salary_calculator_dict.update({'custom_basic_per_annum':custom_basic_per_annum, 'custom_basic':custom_basic, 'custom_hra_per_annum':custom_hra_per_annum, 'custom_hra':custom_hra})
	return salary_calculator_dict