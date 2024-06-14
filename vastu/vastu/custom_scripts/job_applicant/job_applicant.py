import frappe

def validate(doc,method):
    pass
    # branch_doc = frappe.db.get_value("Job Opening", doc.job_title, "custom_zonal_branch_manager_name")
    # doc.custom_reporting_manager = branch_doc



@frappe.whitelist()
def set_functional_head():
	get_functional_heads = frappe.db.sql("""SELECT parent from `tabHas Role` where role = 'Functional Head' and parenttype = 'User' and parent != 'Administrator' """, as_dict =1)
	get_fh_list = [item.parent for item in get_functional_heads]
	return get_fh_list



@frappe.whitelist()
def set_cxo():
	get_cxo = frappe.db.sql("""SELECT parent from `tabHas Role` where role = 'CXO' and parenttype = 'User' and parent != 'Administrator' """, as_dict =1)
	get_cxo_list = [item.parent for item in get_cxo]
	return get_cxo_list



@frappe.whitelist()
def get_employee_code(user):
	emp_list = frappe.get_all("Employee" , filters={"user_id" : user})
	if len(emp_list) > 0:
		return emp_list[0].name
