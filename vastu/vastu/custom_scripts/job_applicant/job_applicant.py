import frappe

def validate(doc,method):
    pass
    # branch_doc = frappe.db.get_value("Job Opening", doc.job_title, "custom_zonal_branch_manager_name")
    # doc.custom_reporting_manager = branch_doc

@frappe.whitelist()
def get_employee_code(user):
	emp_list = frappe.get_all("Employee" , filters={"user_id" : user})
	if len(emp_list) > 0:
		return emp_list[0].name