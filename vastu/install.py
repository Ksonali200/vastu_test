import frappe
from frappe import _



# def after_install():
# 	set_user_permissions()
	
    
def set_user_permissions():
	x = frappe.get_single("Vastu Settings")
	x.exeute_upload_process()

def update_holidaylist():
	emp_list = frappe.get_all("Employee")
	no=1
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		
		print("........",no)
		no += 1
		if emp_doc.state:
			get_holiday = frappe.get_all('Holiday List', filters={'custom_state':emp_doc.state})
			if get_holiday:
				frappe.db.set_value("Employee", emp_doc.name, "holiday_list", get_holiday[0].name)