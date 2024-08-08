from warnings import filters
import frappe
from frappe.model.mapper import get_mapped_doc
from datetime import datetime, timedelta

def validate(doc,method):
	jonig_date_conf_lis= frappe.get_all("Employee Joining Date Confirmation",filters={'job_applicant' :doc.job_applicant})
	for i in jonig_date_conf_lis:
		jonig_date_conf_doc=frappe.get_doc("Employee Joining Date Confirmation" , i.name)
		doc.branch =jonig_date_conf_doc.branch
		doc.custom_branch_hr_manager =jonig_date_conf_doc.branch_hr_manager


@frappe.whitelist()
def get_actual_joinig_date(job_applicant):
	if job_applicant:
		pre_joining = None
		if not frappe.db.exists("Employee Joining Date Confirmation",{'job_applicant':job_applicant}):
			frappe.throw("Please enter the date of joining on the <b>Employee Joining Date Confirmation form </b>from  the Hiring Manager.")
		print(get_actual_joinig_date)
		joing_date_confirmation = frappe.get_doc("Employee Joining Date Confirmation",
				{'job_applicant':job_applicant},"name")
		job_applicant_doc = frappe.get_doc("Job Applicant", job_applicant)


		
		pre_joining_list = frappe.get_all("Employee Pre Joining", filters={'personal_email_id': job_applicant_doc.email_id})
		if pre_joining_list:
			for rec in pre_joining_list:
				pre_joining = rec.name
		if joing_date_confirmation:
			return joing_date_confirmation.get('actual_joining_date'), job_applicant_doc, pre_joining
		else:
			return 0
		

@frappe.whitelist()
def fetch_task_status(doc_name):
	if frappe.db.exists("Employee Onboarding", {"name":doc_name}):
		doc = frappe.get_doc("Employee Onboarding", doc_name)
		if doc.activities:
			for i in doc.activities:
				task_status=frappe.get_value("Task", i.task,"Status")
				i.db_set("custom_status",task_status)
				frappe.db.commit()


@frappe.whitelist()
def make_employee(source_name, target_doc=None):
	doc = frappe.get_doc("Employee Onboarding", source_name)
	doc.validate_employee_creation()

	def set_missing_values(source, target):
		target.personal_email = frappe.db.get_value("Job Applicant", source.job_applicant, "email_id")
		target.status = "Active"

	doc = get_mapped_doc(
		"Employee Onboarding",
		source_name,
		{
			"Employee Onboarding": {
				"doctype": "Employee",
				"field_map": {
					"first_name": "employee_name",
					"employee_grade": "grade",
				},
			}
		},
		target_doc,
		set_missing_values,
		ignore_permissions=True
	)
	pre_join_doc = frappe.get_doc("Employee Pre Joining", doc.custom_employee_pre_joning)
	today = doc.date_of_joining
	print("....ggggg",today)
	next_year_date = today + timedelta(days=365)
	print("................oooo",next_year_date)
	
	doc.final_confirmation_date = next_year_date
	doc.name_as_per_aadhar = pre_join_doc.employee_name
	doc.first_name = pre_join_doc.first_name
	doc.middle_name = pre_join_doc.middle_name
	doc.last_name = pre_join_doc.last_name
	doc.personal_email = pre_join_doc.personal_email_id
	doc.user_id = pre_join_doc.personal_email_id
	doc.date_of_joining = pre_join_doc.expected_doj
	doc.gender = pre_join_doc.gender
	doc.fathers_name = pre_join_doc.father_full_name
	doc.date_of_birth = pre_join_doc.date_of_birth
	doc.cell_number = pre_join_doc.contact_number
	doc.emergency_phone_number = pre_join_doc.emergency_contact_number
	doc.aadhar_number = pre_join_doc.aadhar_number
	doc.pan_number = pre_join_doc.pan_card_number
	doc.current_address = pre_join_doc.residential_address
	doc.permanent_address = pre_join_doc.permanent_address
	doc.city = pre_join_doc.city
	doc.state = pre_join_doc.state

	doc.bank_name = pre_join_doc.bank_name
	doc.bank_ac_no = pre_join_doc.bank_account_number
	doc.ifsc_code = pre_join_doc.bank_ifsc_code

	doc.marital_status = pre_join_doc.marital_status
	doc.marriage_date = pre_join_doc.date_of_marriage

	doc.custom_cibil_report = pre_join_doc.cibil_report
	doc.custom_medical_fitness_certificate = pre_join_doc.medical_fitness_certificate
	doc.custom_resignation_acceptance_mail = pre_join_doc.resignation_acceptance_mail
	doc.custom_self_declaration = pre_join_doc.self_declaration
	doc.custom_cancelled_chequepassbook = pre_join_doc.cancelled_chequepassbook
	doc.custom_highest_education_certificate__marksheet = pre_join_doc.highest_education_certificate__marksheet
	doc.custom_hr_compliance_form = pre_join_doc.hr_compliance_form
	doc.custom_passport_size_photo = pre_join_doc.passport_size_photo


	
	doc.custom_family_details = []
	for ii in pre_join_doc.custom_family_details:
		doc.append("custom_family_details",{
			'full_name': ii.full_name,
			'date_of_birth': ii.date_of_birth,
			'age': ii.age,
			'gender': ii.gender,
			'relation': ii.relation,
		})

	doc.custom_nominees = []
	for jj in pre_join_doc.custom_nominees:
		doc.append("custom_nominees",{
			'nominee_name': jj.nominee_name,
			'nominee_relation': jj.nominee_relation,
			'nominee_dob': jj.nominee_dob,
			'nominee_gender': jj.nominee_gender,
			'nominee_': jj.nominee_,
		})
	
	doc.save(ignore_permissions=True)
	
	permission_doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=frappe.session.user,
						allow="Employee",
						for_value=doc.name,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
			)).insert(ignore_permissions=True)
	return doc