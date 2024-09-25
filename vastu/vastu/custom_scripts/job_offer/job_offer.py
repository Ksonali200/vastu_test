import frappe
from frappe.model.document import Document
from frappe.utils import nowdate,getdate
from frappe.utils import add_months,add_days
from frappe.desk.form.utils import  add_comment
from frappe.utils.password import update_password
from frappe.utils import getdate, get_datetime, flt, nowdate, cstr, today



def on_update_after_submit(doc,method):
	if doc.status == "Back Out":
		user_doc = frappe.get_doc("User", doc.get('applicant_email'))
		user_doc.db_set("enabled", 0)


def after_insert(doc, method):
	doc.db_set("custom_old_job_offer_name", doc.name)



	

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
def salary_calculator(custom_ctc_per_annum, custom_state,name):
	custom_esic_employer_per_annum = 0
	custom_esic_employer = 0
	custom_other_allowance_per_annum = 0
	custom_other_allowance = 0
	custom_lta = 0
	custom_lta_per_annum = 0
	get_doc = frappe.get_doc('Job Offer', name)

	if get_doc.custom_lunch_allow == None:
		get_doc.custom_lunch_allow_per_annum = 0
		get_doc.custom_lunch_allow = 0
	else:
		get_doc.custom_lunch_allow_per_annum = 12 * int(get_doc.custom_lunch_allow)


	# LTA Calculation		
	if int(1500000) >= int(custom_ctc_per_annum) >= int(1000000):
		custom_lta_per_annum = int(50000)
		custom_lta = int(50000/12)
	elif 1500000 < int(custom_ctc_per_annum):
		custom_lta_per_annum = int(150000)
		custom_lta = int(custom_lta_per_annum)/12
	else:
		custom_lta_per_annum = 0
		custom_lta = 0


	if get_doc.custom_pf_employer != None:
		custom_pf_employer = get_doc.custom_pf_employer
		custom_pf_employer_per_annum = get_doc.custom_pf_employer_per_annum
	else:
		custom_pf_employer_per_annum = 0
		custom_pf_employer = 0
	

	

	salary_calculator_dict = {}
	# ----------------------------------Calculate Basic-------------------------------
	custom_basic_per_annum = round((int(custom_ctc_per_annum))*(40/100),0)
	custom_basic = round(int(custom_basic_per_annum)/12,0)

	# ----------------------------------Calculate HRA-------------------------------
	custom_hra_per_annum = round((int(custom_basic_per_annum))*(50/100),0)
	custom_hra = round(int(custom_hra_per_annum)/12,0)

	# --------------------------------Calculate Gratuity-------------------------------
	custom_gratuity_per_annum = round(int(custom_basic_per_annum)*(4.81/100),0)
	custom_gratuity = round(int(custom_gratuity_per_annum)/12, 0)



	# --------------------------------State Bounce -------------------------------------
	if int(custom_basic) < int(21000):
		custom_state_bonus_per_annum = 1400 * 12
		custom_state_bonus = 1400
	else:
		custom_state_bonus_per_annum = 0
		custom_state_bonus = 0


	# --------------------------------ESIC-------------------------------------
	if int(custom_basic_per_annum) <= 252000:
		custom_esic_employer = round(int(custom_basic_per_annum) * (3.25/100),0)
		custom_esic_employer_per_annum = round(int(custom_esic_employer) * 12,0)
	else:
		custom_esic_employer = 0
		custom_esic_employer_per_annum = 0

	# --------------------------------CTC-------------------------------------
	custom_fixed_ctc_per_annum = round(int(custom_ctc_per_annum)-int(custom_basic)- int(custom_hra) - int(get_doc.custom_lunch_allow) - int(custom_gratuity) - int(custom_esic_employer) - int(custom_lta),0)

	custom_fixed_ctc = round(int(custom_fixed_ctc_per_annum)/12,0)


	# --------------------------------------PF Employee-------------------------------------
	if int(custom_basic)< 15000:
		custom_pf_employer = round(int(int(custom_fixed_ctc) - int(custom_hra))*(12/100),0)
		custom_pf_employer_per_annum = round(int(custom_pf_employer) * 12,0)
	else:
		custom_pf_employer= 1800
		custom_pf_employer_per_annum = 1800*12
	
	# --------------------------------------Other Allownce-------------------------------------
	custom_other_allowance_per_annum = round(int(custom_ctc_per_annum)-int(custom_basic_per_annum)- int(custom_hra_per_annum) - int(get_doc.custom_lunch_allow_per_annum) - int(custom_pf_employer_per_annum)-int(custom_gratuity_per_annum) - int(custom_esic_employer_per_annum) - int(custom_lta_per_annum), 0)
	custom_other_allowance = round(int(custom_other_allowance_per_annum)/12, 0)
	
	
	custom_fixed_ctc_per_annum = round(int(custom_basic_per_annum) + int(custom_hra_per_annum) - int(get_doc.custom_lunch_allow_per_annum) + int(custom_other_allowance_per_annum) + int(custom_lta_per_annum) + int(custom_state_bonus_per_annum), 0)
	custom_fixed_ctc = round(int(custom_fixed_ctc_per_annum)/12,0)

	

	custom_other_allowance_fixed_pm_gross = int(custom_basic) + int(custom_hra) + int(custom_other_allowance)+int(custom_state_bonus) + int(custom_lta)


	custom_total_ctc = round(int(custom_fixed_ctc) + int(custom_pf_employer) + int(custom_esic_employer) + int(custom_gratuity),0)
	custom_total_ctc_per_annum = round(int(custom_fixed_ctc_per_annum) + int(custom_pf_employer_per_annum) + int(custom_esic_employer_per_annum) + int(custom_gratuity_per_annum), 0)
	
	salary_calculator_dict.update({'custom_basic_per_annum':custom_basic_per_annum, 
								   'custom_basic':custom_basic, 

								   'custom_hra_per_annum':custom_hra_per_annum, 
								   'custom_hra':custom_hra, 

								   'custom_state_bonus_per_annum':custom_state_bonus_per_annum,
								   'custom_state_bonus':custom_state_bonus,

								   'custom_gratuity_per_annum':custom_gratuity_per_annum, 
								   'custom_gratuity':custom_gratuity, 

								   'custom_pf_employer':custom_pf_employer,
								   'custom_pf_employer_per_annum':custom_pf_employer_per_annum, 

								   'custom_esic_employer_per_annum':custom_esic_employer_per_annum, 
								   'custom_esic_employer':custom_esic_employer,
								   
								   'custom_other_allowance_fixed_pm_gross':custom_other_allowance_fixed_pm_gross,

								   'custom_other_allowance_per_annum':custom_other_allowance_per_annum,
								   'custom_other_allowance':custom_other_allowance,

								   'custom_fixed_ctc':custom_fixed_ctc, 
								   'custom_fixed_ctc_per_annum':custom_fixed_ctc_per_annum, 

								   'custom_total_ctc':custom_total_ctc, 
								   'custom_total_ctc_per_annum':custom_total_ctc_per_annum,

								   'custom_lunch_allow_per_annum':get_doc.custom_lunch_allow_per_annum,
								   'custom_lta':custom_lta, 'custom_lta_per_annum':custom_lta_per_annum})

	return salary_calculator_dict