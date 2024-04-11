import frappe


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