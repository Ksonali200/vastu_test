import frappe
from frappe import _
from frappe.permissions import (
	add_user_permission,
	get_doc_permissions,
	has_permission,
	remove_user_permission,
	set_user_permission_if_allowed,
)

@frappe.whitelist()
def delete_custom_records():
    records_to_delete = [
        "Job Offer Print - Vastu",
        "Job Offer",
        "Job Offer print"
    ]

    for record in records_to_delete:
        frappe.db.sql("DELETE FROM `tabPrint Format` WHERE name = %s", (record,))

    frappe.db.commit()


# def update_lms_user_permission():
# 	emp_list = frappe.get_all("LMS Enrollment")
# 	for i in emp_list:
# 		emp_doc = frappe.get_doc("LMS Enrollment", i.name)
# 		ignore_permissions= True
# 		lms_user_permission_exists = frappe.db.exists(
# 			"User Permission", {"allow": "LMS Enrollment", "for_value": emp_doc.name, "user": emp_doc.member})
# 		if not lms_user_permission_exists:
# 			doc = frappe.get_doc(
# 				dict(
# 					doctype="User Permission",
# 					user=emp_doc.member,
# 					allow="LMS Enrollment",
# 					for_value=emp_doc.name,
# 					is_default=0,
# 					applicable_for=None,
# 					apply_to_all_doctypes=1,
# 					hide_descendants=0,
# 				)).insert(ignore_permissions=ignore_permissions)

# 	emp_lists = frappe.get_all("LMS Enrollment")
# 	for i in emp_lists:
# 		emp_docs = frappe.get_doc("LMS Enrollment", i.name)
# 		ignore_permissions= True
# 		lmss_user_permission_exists = frappe.db.exists(
# 			"User Permission", {"allow": "LMS Course", "for_value": emp_docs.course, "user": emp_docs.member})
# 		if not lmss_user_permission_exists:
# 			doc = frappe.get_doc(
# 				dict(
# 					doctype="User Permission",
# 					user=emp_docs.member,
# 					allow="LMS Course",
# 					for_value=emp_docs.course,
# 					is_default=0,
# 					applicable_for=None,
# 					apply_to_all_doctypes=1,
# 					hide_descendants=0,
# 				)).insert(ignore_permissions=ignore_permissions)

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

# def update_notice_period_employee():
# 	emp_list = frappe.get_all("Employee", filters={"status": "Active", "confirmation_status":"On Probation","abbreviates":["in",['FOS', 'SM']]})
# 	print("................",len(emp_list))
# 	no=1
# 	for i in emp_list:
# 		print(".....1.....",no)
# 		no += 1
# 		frappe.db.set_value("Employee", i.name, "notice_number_of_days", 7)
# 		frappe.db.commit()


# def update_branch_user_permission():
# 	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
# 	for i in emp_list:
# 		emp_doc = frappe.get_doc("Employee", i.name)
# 		if emp_doc.l1_manager:
# 			ignore_permissions= True
# 			brach_user_permission_exists = frappe.db.exists(
# 				"User Permission", {"allow": "Branch", "for_value": emp_doc.branch, "user": emp_doc.l1_manager})
# 			if not brach_user_permission_exists:
# 				doc = frappe.get_doc(
# 					dict(
# 						doctype="User Permission",
# 						user=emp_doc.l1_manager,
# 						allow="Branch",
# 						for_value=emp_doc.branch,
# 						is_default=0,
# 						applicable_for=None,
# 						apply_to_all_doctypes=1,
# 						hide_descendants=0,
# 					)).insert(ignore_permissions=ignore_permissions)

# 		if emp_doc.l2_manager:
# 			ignore_permissions= True
# 			brach_user_permission_exists = frappe.db.exists(
# 				"User Permission", {"allow": "Branch", "for_value": emp_doc.branch, "user": emp_doc.l2_manager})
# 			if not brach_user_permission_exists:
# 				doc = frappe.get_doc(
# 					dict(
# 						doctype="User Permission",
# 						user=emp_doc.l2_manager,
# 						allow="Branch",
# 						for_value=emp_doc.branch,
# 						is_default=0,
# 						applicable_for=None,
# 						apply_to_all_doctypes=1,
# 						hide_descendants=0,
# 					)).insert(ignore_permissions=ignore_permissions)

# 		if emp_doc.hr_manager:
# 			ignore_permissions= True
# 			brach_user_permission_exists = frappe.db.exists(
# 				"User Permission", {"allow": "Branch", "for_value": emp_doc.branch, "user": emp_doc.hr_manager})
# 			if not brach_user_permission_exists:
# 				doc = frappe.get_doc(
# 					dict(
# 						doctype="User Permission",
# 						user=emp_doc.hr_manager,
# 						allow="Branch",
# 						for_value=emp_doc.branch,
# 						is_default=0,
# 						applicable_for=None,
# 						apply_to_all_doctypes=1,
# 						hide_descendants=0,
# 					)).insert(ignore_permissions=ignore_permissions)

# 		if emp_doc.exit_manager:
# 			ignore_permissions= True
# 			brach_user_permission_exists = frappe.db.exists(
# 				"User Permission", {"allow": "Branch", "for_value": emp_doc.branch, "user": emp_doc.exit_manager})
# 			if not brach_user_permission_exists:
# 				doc = frappe.get_doc(
# 					dict(
# 						doctype="User Permission",
# 						user=emp_doc.exit_manager,
# 						allow="Branch",
# 						for_value=emp_doc.branch,
# 						is_default=0,
# 						applicable_for=None,
# 						apply_to_all_doctypes=1,
# 						hide_descendants=0,
# 					)).insert(ignore_permissions=ignore_permissions)

# 		if emp_doc.hr_manager:
# 			ignore_permissions= True
# 			brach_user_permission_exists = frappe.db.exists(
# 				"User Permission", {"allow": "Zone", "for_value": emp_doc.zone, "user": emp_doc.hr_manager})
# 			if not brach_user_permission_exists:
# 				doc = frappe.get_doc(
# 					dict(
# 						doctype="User Permission",
# 						user=emp_doc.hr_manager,
# 						allow="Zone",
# 						for_value=emp_doc.zone,
# 						is_default=0,
# 						applicable_for=None,
# 						apply_to_all_doctypes=1,
# 						hide_descendants=0,
# 					)).insert(ignore_permissions=ignore_permissions)
		

# def update_company_user_permission():
# 	emp_list = frappe.get_all("Employee", filters={"status": "Active"})
# 	for i in emp_list:
# 		emp_doc = frappe.get_doc("Employee", i.name)
# 		if emp_doc.l1_manager:
# 			ignore_permissions= True
# 			company_user_permission_exists = frappe.db.exists(
# 				"User Permission", {"allow": "Company", "for_value": emp_doc.company, "user": emp_doc.l1_manager})
# 			print("......yes.......",company_user_permission_exists)	
# 			if not company_user_permission_exists:
# 				print("......No.......",company_user_permission_exists)
# 				doc = frappe.get_doc(
# 					dict(
# 						doctype="User Permission",
# 						user=emp_doc.l1_manager,
# 						allow="Company",
# 						for_value=emp_doc.company,
# 						is_default=0,
# 						applicable_for=None,
# 						apply_to_all_doctypes=1,
# 						hide_descendants=0,
# 					)).insert(ignore_permissions=ignore_permissions)

# 		if emp_doc.l2_manager:
# 			ignore_permissions= True
# 			company_user_permission_exists = frappe.db.exists(
# 				"User Permission", {"allow": "Company", "for_value": emp_doc.company, "user": emp_doc.l2_manager})
# 			print("...................No1.......",company_user_permission_exists)	
# 			if not company_user_permission_exists:
# 				print("...............Yes1.......",company_user_permission_exists)
# 				doc = frappe.get_doc(
# 					dict(
# 						doctype="User Permission",
# 						user=emp_doc.l2_manager,
# 						allow="Company",
# 						for_value=emp_doc.company,
# 						is_default=0,
# 						applicable_for=None,
# 						apply_to_all_doctypes=1,
# 						hide_descendants=0,
# 					)).insert(ignore_permissions=ignore_permissions)

# 		if emp_doc.hr_manager:
# 			ignore_permissions= True
# 			company_user_permission_exists = frappe.db.exists(
# 				"User Permission", {"allow": "Company", "for_value": emp_doc.company, "user": emp_doc.hr_manager})
# 			print("...................................No2.......",company_user_permission_exists)	
# 			if not company_user_permission_exists:
# 				print("..................................Yes2.......",company_user_permission_exists)
# 				doc = frappe.get_doc(
# 					dict(
# 						doctype="User Permission",
# 						user=emp_doc.hr_manager,
# 						allow="Company",
# 						for_value=emp_doc.company,
# 						is_default=0,
# 						applicable_for=None,
# 						apply_to_all_doctypes=1,
# 						hide_descendants=0,
# 					)).insert(ignore_permissions=ignore_permissions)

# 		if emp_doc.exit_manager:
# 			ignore_permissions= True
# 			company_user_permission_exists = frappe.db.exists(
# 				"User Permission", {"allow": "Company", "for_value": emp_doc.company, "user": emp_doc.exit_manager})
# 			print(".........................................................No3.......",company_user_permission_exists)	
# 			if not company_user_permission_exists:
# 				print("....................................................Yes3.......",company_user_permission_exists)
# 				doc = frappe.get_doc(
# 					dict(
# 						doctype="User Permission",
# 						user=emp_doc.exit_manager,
# 						allow="Company",
# 						for_value=emp_doc.company,
# 						is_default=0,
# 						applicable_for=None,
# 						apply_to_all_doctypes=1,
# 						hide_descendants=0,
# 					)).insert(ignore_permissions=ignore_permissions)



# emp_list = frappe.get_all("Employee", filters={"status": "Inactive"})
# for i in emp_list:
# 	emp_doc = frappe.get_doc("Employee", i.name)
# 	if emp_doc.user_id:
# 		user_doc = frappe.get_doc("User", emp_doc.user_id)
# 		user_doc.db_set("enabled", 0)	


def update_attendance_shift():
	atendace_list = frappe.get_all("Attendance" ,filters={"shift": ["is", "not set"],'attendance_date' :['between', ['2024-09-01', '2024-09-30']]},fields=["*"])
	for i in atendace_list:
		empl_shift = frappe.get_value("Employee",i.employee,"default_shift")
		frappe.db.set_value("Attendance", i.name, "shift", empl_shift)
	frappe.db.commit()

		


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
				





				