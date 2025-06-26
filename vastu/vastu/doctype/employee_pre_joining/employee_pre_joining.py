# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import re

from frappe.utils import PHONE_NUMBER_PATTERN



PAN_NUMBER_PATTERN = re.compile(r"([a-zA-Z0-9]){10,10}$")
AADHAR_NUMBER_PATTERN = re.compile(r"([0-9]){12,12}$")
PHONE_NUMBER_PATTERN = re.compile(r"([0-9]){10,10}$")
IFSC_CODE_PATTERN = re.compile(r"[a-zA-Z]{4}0[a-zA-Z0-9]{6}$")
AS_PER_AADHAR_NAME = re.compile(r"([a-zA-Z ]){0,50}$")


class EmployeePreJoining(Document):
	@frappe.whitelist(allow_guest=True)


	def after_insert(self):
		user_role = frappe.get_roles(self.user)
		user_permissions = frappe.get_all(
								
								"User Permission", 
								filters={'user': self.user, 'for_value': self.name, 'applicable_for':self.doctype}, 
								fields=['name']
								)
		
		if not user_permissions:
			if "Employee Pre Joining" in user_role or "Applicant" in user_role:
				user_permission_doc = frappe.new_doc("User Permission")
				user_permission_doc.user = self.user
				user_permission_doc.allow = self.doctype

				user_permission_doc.for_value = self.name
				user_permission_doc.apply_to_all_doctypes = 0
				user_permission_doc.hide_descendants = 1
				user_permission_doc.applicable_for = self.doctype
				user_permission_doc.insert(ignore_permissions=True)

	def validate(self):
		if self.is_new():
			self.user=frappe.session.user
		self.validate_fields()
		self.fetch_job_offer()
		self.fetch_job_requisition()
		self.limit_validate_nominees()
    
	def limit_validate_nominees(self):
		if self.opt_mediclaim =="Single Parent":
			if len(self.custom_nominees) != 1:
				frappe.throw("You Can Add Only One Nominee")

		if self.opt_mediclaim =="Double Parents":
			if len(self.custom_nominees) != 2:
				frappe.throw("You Can Add Only Two Nominees")		
   		
	def fetch_job_offer(self):
		job_ofr_list=frappe.get_all("Job Applicant",filters={'email_id': self.personal_email_id})	
		for i in job_ofr_list:
			job_ofr_doc=frappe.get_doc("Job Applicant" ,i.name) 
			self.job_applicant = job_ofr_doc.name
			self.hiring_manager = job_ofr_doc.custom_hiring_manager_id
			self.hiring_manager_name = job_ofr_doc.custom_hiring_manager_name
			 
			 
	def fetch_job_requisition(self):
		
		job_ofr_list=frappe.get_all("Job Offer",filters={'applicant_email': self.personal_email_id})	
		for i in job_ofr_list:
			job_ofr_doc=frappe.get_doc("Job Offer" ,i.name)

			job_req_doc=frappe.get_doc("Job Requisition" ,job_ofr_doc.job_requisition)

			self.job_requisition = job_req_doc.name
			self.requested_by_name = job_req_doc.requested_by_name
			self.requested_by_email = frappe.get_value("Employee", job_req_doc.requested_by, "company_email")
			self.hr_manager = job_req_doc.custom_zonal_branch_manager
			self.hr_manager_email = job_req_doc.custom_zonal_branch_manager_id
			self.hr_manager_name =  job_req_doc.custom_zonal_branch_manager_name
    
	def validate_fields(self):
		for data_field in self.meta.get_data_fields():
			data = self.get(data_field.fieldname)
			data_field_options = data_field.get("options")

			if data_field_options == "PAN":
				self.afs_validate_pan_number(data, throw=True)

			if data_field_options == "Aadhar":
				self.afs_validate_aadhar_number(data, throw=True)

			if data_field_options == "Ifsc":
				self.afs_validate_ifsc_code(data, throw=True)

			if data_field_options == "Phone":
				self.afs_validate_phone_mnumber(data, data_field.get("label"), throw=True)	

			if data_field_options == "Aadhar Name":
				self.as_validate_aadhar_name(data, data_field.get("label") ,throw=True)	

					


	def afs_validate_pan_number(self ,pan_card_number, throw=False):
		if not pan_card_number:
			return False

		pan = pan_card_number.strip()
		match = PAN_NUMBER_PATTERN.match(pan_card_number)
		if not match and throw:
			frappe.throw(
				frappe._("{0} is not a valid PAN Number").format(pan_card_number), frappe.InvalidPhoneNumberError
			)

		return bool(match)


	def afs_validate_aadhar_number(self,aadhar_number, throw=False):
		if not aadhar_number:
			return False

		aadhar_number = aadhar_number.strip()
		match = AADHAR_NUMBER_PATTERN.match(aadhar_number)
		if not match and throw:
			frappe.throw(
				frappe._("{0} is not a valid Aadhar Number").format(aadhar_number), frappe.InvalidPhoneNumberError
			)

		return bool(match)

		

	def afs_validate_ifsc_code(self,bank_ifsc_code, throw=False):
		if not bank_ifsc_code:
			return False

		bank_ifsc_code = bank_ifsc_code.strip()
		match = IFSC_CODE_PATTERN.match(bank_ifsc_code)
		if not match and throw:
			frappe.throw(
				frappe._("{0} is not a valid IFSC Code ").format(bank_ifsc_code), frappe.InvalidPhoneNumberError
			)

		return bool(match)				
    
	def as_validate_aadhar_name(self,employee_name, field_name, throw=False):
		if not employee_name:
			return False

		employee_name = employee_name.strip()
		match = AS_PER_AADHAR_NAME.match(employee_name)
		if not match and throw:
			frappe.throw(
				frappe._("{0} is not a valid {1}").format(employee_name ,field_name), frappe.InvalidPhoneNumberError
			)

		return bool(match)

	def afs_validate_phone_mnumber(self,contact_number, field_name,throw=False):
		if not contact_number:
			return False

		contact_number = contact_number.strip()
		match = PHONE_NUMBER_PATTERN.match(contact_number)
		if not match and throw:
			frappe.throw(
				frappe._("{0} is not a valid {1}").format(contact_number, field_name), frappe.InvalidPhoneNumberError
			)

		return bool(match)
	


@frappe.whitelist(allow_guest=True)
def download_medical_fitness(company):
	if company == 'Vastu Finserve India Private Limited':
		medical_template = frappe.db.get_single_value("HR Templates Settings", "medical_fitness_form_for_vastu_finserve_india_private_limited")
		if medical_template:
			return medical_template
	else:
		medical_template = frappe.db.get_single_value("HR Templates Settings", "medical_fitness_form_template")
		if medical_template:
			return medical_template


@frappe.whitelist(allow_guest=True)
def download_self_declaration_form(company):
	if company == 'Vastu Finserve India Private Limited':
		self_declaration_template = frappe.db.get_single_value("HR Templates Settings", "self_declaration_form_for_vastu_finserve_india_private_limited")
		if self_declaration_template:
			return self_declaration_template
	else:
		self_declaration_template = frappe.db.get_single_value("HR Templates Settings", "self_declaration_form_template")
		if self_declaration_template:
			return self_declaration_template


@frappe.whitelist(allow_guest=True)
def download_hr_form(company):
	if company == 'Vastu Finserve India Private Limited':
		hr_compliance_template = frappe.db.get_single_value("HR Templates Settings", "hr_compliance_form_for_vastu_finserve_india_private_limited")
		if hr_compliance_template:
			return hr_compliance_template
	else:
		hr_compliance_template = frappe.db.get_single_value("HR Templates Settings", "hr_compliance_form_template")
		if hr_compliance_template:
			return hr_compliance_template

@frappe.whitelist()
def fetch_job_offer(email_id):
    job_ofr_list = frappe.get_all("Job Applicant", filters={'email_id': email_id})
    if job_ofr_list:
        job_ofr_doc = frappe.get_doc("Job Applicant", job_ofr_list[0].name)
        return job_ofr_doc.as_dict()