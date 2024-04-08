import frappe


@frappe.whitelist()
def get_actual_joinig_date(job_applicant):
	if job_applicant:
		if not frappe.db.exists("Employee Joining Date Confirmation",{'job_applicant':job_applicant}):
			frappe.throw("Please Enter Date of Joining")
		print(get_actual_joinig_date)
		joing_date_confirmation = frappe.get_doc("Employee Joining Date Confirmation",
				{'job_applicant':job_applicant},"name")
		print("------joing_date_confirmation----------",joing_date_confirmation)
		if joing_date_confirmation:
			return joing_date_confirmation.get('actual_joining_date')
		else:
			return 0