import frappe
from frappe import _
from frappe.permissions import (
	add_user_permission,
	get_doc_permissions,
	has_permission,
	remove_user_permission,
	set_user_permission_if_allowed,
)


# def after_install():
# 	set_user_permissions()

# def emp_resignation_update():
# 	emp_resignation_list = frappe.get_all("Employee Resignation",
# 						filters={"workflow_state" :["in",["Withdrawn","Retain","Cancelled","Rejected"]]}, fields=["*"])
# 	print("......................................",emp_resignation_list)					
# 	for i in emp_resignation_list:
# 		frappe.db.set_value("Employee", i.employee, "resignation_letter_date", None)
# 		print(".................employeee")
# 		frappe.db.set_value("Employee", i.employee, "relieving_date", None)										
# 	frappe.db.commit()

    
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

		ignore_permissions= True
		if emp_doc.holiday_list and emp_doc.user_id:
			holiday_user_permission_exists = frappe.db.exists(
				"User Permission", {"allow": "Holiday List", "for_value": emp_doc.holiday_list, "user": emp_doc.user_id})
			if not holiday_user_permission_exists:
				print("....user....",emp_doc.user_id)
				print("......holiday.......",emp_doc.holiday_list)
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user = emp_doc.user_id,
						allow="Holiday List",
						for_value= emp_doc.holiday_list,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)
				