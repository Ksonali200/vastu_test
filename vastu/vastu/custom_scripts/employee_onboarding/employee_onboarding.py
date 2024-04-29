from warnings import filters
import frappe
from frappe.model.mapper import get_mapped_doc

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

	return doc