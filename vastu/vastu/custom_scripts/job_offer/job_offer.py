import frappe
from frappe.model.document import Document
from frappe.utils import nowdate,getdate
from frappe.utils import add_months,add_days
from frappe.desk.form.utils import  add_comment
from frappe.utils.password import update_password
from frappe.utils import getdate, get_datetime, flt, nowdate, cstr, today
from sympy import symbols, Eq, solve
import math
import json


@frappe.whitelist()
def update_reason(name, reason):
    doc = frappe.get_doc("Job Offer", name)
    doc.custom_reason_for_send_back = reason
    doc.save()
    frappe.db.commit()

     
def on_update_after_submit(doc,method):
	print("Doone")
	if doc.status == "Back Out":
		user_doc = frappe.get_doc("User", doc.get('applicant_email'))
		user_doc.db_set("enabled", 0)
	try:
		if doc and doc.status=="Accepted":
			 
			user_doc = create_user(doc)
			if user_doc:
				doc.db_set("applicant_user",  user_doc.get('name'))
				doc.db_set("applicant_pass", doc.new_pass)
				# doc.applicant_user = user_doc.get('name')
				# doc.applicant_pass = doc.new_pass
				# doc.save()
				print("user done")
				frappe.db.commit()
	except Exception as e:
		frappe.log_error(e)

def after_insert(doc, method):
	doc.db_set("custom_old_job_offer_name", doc.name)

def before_submit(doc,method):
	print("test")
	try:
		if doc and doc.status=="Accepted":
			print("done")
			user_doc = create_user(doc)
			if user_doc:
				doc.db_set("applicant_user",  user_doc.get('name'))
				doc.db_set("applicant_pass", doc.new_pass)
				# doc.applicant_user = user_doc.get('name')
				# doc.applicant_pass = doc.new_pass
				# doc.save()
				print("user done")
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


def validate(doc,method):
	print("*******************************")
	
	custom_esic_employer_per_annum = 0
	custom_esic_employer = 0
	custom_other_allowance_per_annum = 0
	custom_other_allowance = 0
	custom_lta = 0
	custom_lta_per_annum = 0
	# doc = frappe.get_doc('Job Offer', doc.name)

	custom_ctc_per_annum = doc.custom_ctc_per_annum
	salary_calculator_dict = {}
	
	custom_basic = round(int(custom_ctc_per_annum)/12,0)

	custom_basic_per_annum = round((int(custom_basic))*(40/100),0)

	hra = math.ceil((int(custom_basic_per_annum))*(50/100))

	if int(custom_basic_per_annum) < int(21000):
		custom_state_bonus_per_annum = 1400 * 12
		custom_state_bonus = 1400
	else:
		custom_state_bonus_per_annum = 0
		custom_state_bonus = 0



	if int(1499999) > int(custom_ctc_per_annum) >= int(1000000):
		custom_lta_per_annum = int(50000)
		custom_lta = int(50000/12)
	elif 1499999 < int(custom_ctc_per_annum):
		custom_lta_per_annum = int(150000)
		custom_lta = int(custom_lta_per_annum)/12
	else:
		custom_lta_per_annum = 0
		custom_lta = 0

	custom_gratuity_per_annum = round(int(custom_basic_per_annum)*(4.81/100),0)
	custom_gratuity = round(int(custom_gratuity_per_annum)/12, 0)

	temp_other_allownce = custom_basic - custom_basic_per_annum - hra - custom_state_bonus - custom_lta

	temp_gross_salary = custom_basic_per_annum + hra + custom_state_bonus + custom_lta

	temp_pf = temp_gross_salary - hra



	x = symbols('x')

	equation = Eq(int(temp_gross_salary) + x + (int(temp_pf) + x) * 0.12 + (int(temp_gross_salary) + x) * 0.0325 + int(custom_gratuity_per_annum), int(custom_basic))


	solution = solve(equation, x)
	solution = solution[0]

	Other_allowance = temp_other_allownce - solution

	gross_salary = int(temp_gross_salary) + solution

	custom_pf_employer_ = round(int(int(temp_pf) + int(solution))*(12/100),0)
	if int(custom_pf_employer_)< 1800:
		custom_pf_employer_ = round(int(int(temp_pf) + int(solution))*(12/100),0)
		custom_pf_employer_per_annum = round(int(custom_pf_employer_) * 12,0)
	else:
		custom_pf_employer_= 1800
		custom_pf_employer_per_annum = 1800*12



	if int(gross_salary) < 21000:
		custom_esic_employer = round(int(gross_salary) * (3.25/100),0)
		custom_esic_employer_per_annum = round(int(custom_esic_employer) * 12,0)
	else:
		custom_esic_employer = 0
		custom_esic_employer_per_annum = 0


	tsd = custom_pf_employer_ + custom_esic_employer + custom_gratuity_per_annum

	final_other_allownace = custom_basic - custom_basic_per_annum - hra - custom_state_bonus - custom_lta -tsd


	
	if doc.custom_lunch_allow == None:
		doc.custom_lunch_allow_per_annum = 0
		doc.custom_lunch_allow = 0
	else:
		doc.custom_lunch_allow_per_annum = 12 * int(doc.custom_lunch_allow)
	
	gross_salary_1 = custom_basic_per_annum + hra + custom_state_bonus + custom_lta + final_other_allownace

	total_ctc = gross_salary_1 + custom_pf_employer_ + custom_esic_employer + custom_gratuity_per_annum

	doc.custom_basic_per_annum = custom_basic_per_annum*12
	doc.custom_basic =custom_basic_per_annum

	doc.custom_hra_per_annum =hra*12 
	doc.custom_hra = hra

	doc.custom_state_bonus_per_annum=custom_state_bonus*12
	doc.custom_state_bonus =custom_state_bonus

	doc.custom_gratuity_per_annum =custom_gratuity_per_annum*12
	doc.custom_gratuity_ =custom_gratuity_per_annum

	doc.custom_pf_employer = custom_pf_employer_
	doc.custom_pf_employer_per_annum =custom_pf_employer_*12

	doc.custom_esic_employer_per_annum =custom_esic_employer*12
	doc.custom_esic_employer =custom_esic_employer
	
	doc.custom_other_allowance_fixed_pm_gross =0

	doc.custom_other_allowance_per_annum =final_other_allownace*12
	doc.custom_other_allowance =final_other_allownace

	doc.custom_fixed_ctc =gross_salary_1
	doc.custom_fixed_ctc_per_annum =gross_salary_1*12

	doc.custom_total_ctc =total_ctc 
	doc.custom_total_ctc_per_annum =total_ctc*12

	doc.custom_lunch_allow_per_annum=0

	doc.custom_lta= custom_lta 
	doc.custom_lta_per_annum= custom_lta*12

	state_doc = frappe.get_value("State",doc.custom_state,"custom_wage_value")
	if doc.custom_fixed_ctc <= state_doc:
		frappe.throw("Amount is Less Than the Minimum Wage Amount in State <b>({0})</b>".format(state_doc))

	


	
@frappe.whitelist()
def salary_calculator(custom_ctc_per_annum, custom_state,name):
	custom_esic_employer_per_annum = 0
	custom_esic_employer = 0
	custom_other_allowance_per_annum = 0
	custom_other_allowance = 0
	custom_lta = 0
	custom_lta_per_annum = 0
	get_doc = frappe.get_doc('Job Offer', name)

	salary_calculator_dict = {}
	
	custom_basic = round(int(custom_ctc_per_annum)/12,0)

	custom_basic_per_annum = round((int(custom_basic))*(40/100),0)

	hra = math.ceil((int(custom_basic_per_annum))*(50/100))

	if int(custom_basic_per_annum) < int(21000):
		custom_state_bonus_per_annum = 1400 * 12
		custom_state_bonus = 1400
	else:
		custom_state_bonus_per_annum = 0
		custom_state_bonus = 0



	if int(1499999) > int(custom_ctc_per_annum) >= int(1000000):
		custom_lta_per_annum = int(50000)
		custom_lta = int(50000/12)
	elif 1499999 < int(custom_ctc_per_annum):
		custom_lta_per_annum = int(150000)
		custom_lta = int(custom_lta_per_annum)/12
	else:
		custom_lta_per_annum = 0
		custom_lta = 0

	custom_gratuity_per_annum = round(int(custom_basic_per_annum)*(4.81/100),0)
	custom_gratuity = round(int(custom_gratuity_per_annum)/12, 0)

	temp_other_allownce = custom_basic - custom_basic_per_annum - hra - custom_state_bonus - custom_lta

	temp_gross_salary = custom_basic_per_annum + hra + custom_state_bonus + custom_lta

	temp_pf = temp_gross_salary - hra


	x = symbols('x')

	equation = Eq(int(temp_gross_salary) + x + (int(temp_pf) + x) * 0.12 + (int(temp_gross_salary) + x) * 0.0325 + int(custom_gratuity_per_annum), int(custom_basic))
	# equation = Eq(6400 + x + (4733 + x) * 0.12 + (6400 + x) * 0.0325 + 160, 8333)


	solution = solve(equation, x)
	solution = solution[0]

	Other_allowance = temp_other_allownce - solution

	gross_salary = int(temp_gross_salary) + solution

	custom_pf_employer_ = round(int(int(temp_pf) + int(solution))*(12/100),0)
	if int(custom_pf_employer_)< 1800:
		custom_pf_employer_ = round(int(int(temp_pf) + int(solution))*(12/100),0)
		custom_pf_employer_per_annum = round(int(custom_pf_employer_) * 12,0)
	else:
		custom_pf_employer_= 1800
		custom_pf_employer_per_annum = 1800*12



	if int(gross_salary) < 21000:
		custom_esic_employer = round(int(gross_salary) * (3.25/100),0)
		custom_esic_employer_per_annum = round(int(custom_esic_employer) * 12,0)
	else:
		custom_esic_employer = 0
		custom_esic_employer_per_annum = 0


	tsd = custom_pf_employer_ + custom_esic_employer + custom_gratuity_per_annum

	final_other_allownace = custom_basic - custom_basic_per_annum - hra - custom_state_bonus - custom_lta -tsd


	
	if get_doc.custom_lunch_allow == None:
		get_doc.custom_lunch_allow_per_annum = 0
		get_doc.custom_lunch_allow = 0
	else:
		get_doc.custom_lunch_allow_per_annum = 12 * int(get_doc.custom_lunch_allow)
	
	gross_salary_1 = custom_basic_per_annum + hra + custom_state_bonus + custom_lta + final_other_allownace

	total_ctc = gross_salary_1 + custom_pf_employer_ + custom_esic_employer + custom_gratuity_per_annum

	
	salary_calculator_dict.update({'custom_basic_per_annum':custom_basic_per_annum*12, 
								   'custom_basic':custom_basic_per_annum, 

								   'custom_hra_per_annum':hra*12, 
								   'custom_hra':hra, 

								   'custom_state_bonus_per_annum':custom_state_bonus*12,
								   'custom_state_bonus':custom_state_bonus,

								   'custom_gratuity_per_annum':custom_gratuity_per_annum*12, 
								   'custom_gratuity':custom_gratuity_per_annum, 

								   'custom_pf_employer':custom_pf_employer_,
								   'custom_pf_employer_per_annum':custom_pf_employer_*12, 

								   'custom_esic_employer_per_annum':custom_esic_employer*12, 
								   'custom_esic_employer':custom_esic_employer,
								   
								   'custom_other_allowance_fixed_pm_gross':0,

								   'custom_other_allowance_per_annum':final_other_allownace*12,
								   'custom_other_allowance':final_other_allownace,

								   'custom_fixed_ctc':gross_salary_1, 
								   'custom_fixed_ctc_per_annum':gross_salary_1*12, 

								   'custom_total_ctc':total_ctc, 
								   'custom_total_ctc_per_annum':total_ctc*12,

								   'custom_lunch_allow_per_annum':0,

								   'custom_lta':custom_lta, 
								   'custom_lta_per_annum':custom_lta*12})

	return salary_calculator_dict