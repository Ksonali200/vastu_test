
import frappe
from frappe.permissions import (
	add_user_permission,
	get_doc_permissions,
	has_permission,
	remove_user_permission,
	set_user_permission_if_allowed,
)
from datetime import *
from frappe.utils.background_jobs import enqueue
from erpnext.setup.doctype.employee.employee import Employee
from frappe.desk.reportview import get_match_cond
from frappe.model.rename_doc import rename_doc
from frappe.utils import today, nowdate, getdate
import re

PAN_NUMBER_PATTERN = re.compile(r"([a-zA-Z0-9]){10,10}$")
AADHAR_NUMBER_PATTERN = re.compile(r"([0-9]){12,12}$")


class CustomEmployee(Employee):
	def validate(self):
		from erpnext.controllers.status_updater import validate_status

		validate_status(self.status, ["Active", "Inactive", "Suspended", "Left","Resigned"])

		self.employee = self.name
		self.set_employee_name()
		self.validate_fields()
		self.validate_date()
		self.validate_email()
		self.validate_status()
		self.validate_reports_to()
		self.validate_preferred_email()
		self.create_l1_manager_user_permission()
		self.create_l2_manager_user_permission()
		self.create_hr_manager_user_permission()
		self.create_exit_manager_user_permission()
		self.create_userid_branch_permission()
		# self.create_holiday_user_permission()
		self.inactive_employees_lwd_blank()
		# self.update_employee_resignation()
		# self.inactive_employee_for_future_lwd()
		self.validation_prevent_previous_relieving_date()
		self.name_validation()
		



		if self.user_id:
			self.validate_user_details()
		else:
			existing_user_id = frappe.db.get_value("Employee", self.name, "user_id")
			if existing_user_id:
				user = frappe.get_doc("User", existing_user_id)
				user.save(ignore_permissions=True)
				remove_user_permission("Employee", self.name, existing_user_id)
        
		# Create LMS Enrollment if New USer
		if self.user_id:
			user = frappe.get_doc("User",self.user_id)
			user.append('roles',{
					"doctype": "Has Role",
					"role":"LMS Student"
					})
			user.save(ignore_permissions=True)
		if self.user_id and self.status == "Active" and self.is_new():
			lms_course_list = frappe.get_all("LMS Course" , filters={'custom_enrollment' : 1})
			for i in lms_course_list:
				lms_course_doc = frappe.get_doc("LMS Course",i.name)
				if not frappe.db.exists("LMS Enrollment", {"course": lms_course_doc.name, "member": user.email }):
					lms_enroll_new = frappe.new_doc("LMS Enrollment")
					lms_enroll_new.course = lms_course_doc.name
					lms_enroll_new.member_type = "Student"
					lms_enroll_new.member = user.email
					lms_enroll_new.save(ignore_permissions=True)

		# Set Approver Manager
		if self.l1_manager:
			self.leave_approver = self.l1_manager
			employee_doc = frappe.get_doc("Employee",{'user_id':self.l1_manager},"name")
			if employee_doc:
				self.reports_to = employee_doc.get('name')

		if self.l2_manager:
			self.branch_cost_center = self.l2_manager
			employee_doc = frappe.get_doc("Employee",{'user_id':self.l2_manager},"name")
			if employee_doc:
				self.custom_l2_manager_code = employee_doc.get('name')
			
		#employee user desable status== Inactive
		# if self.status == "Inactive" and self.user_id:
		# 	user_doc = frappe.get_doc("User", self.user_id)
		# 	user_doc.db_set("enabled", 0)
        
		if self.personal_email == self.company_email:
			frappe.throw("Personal Email & Company Email Can Not be Same")

		# Employee User Id can not matche to Reporters
		if self.user_id == self.l2_manager:
			pass
			# frappe.throw("Employee cannot reports to himself")
		if self.user_id == self.hr_manager:
			pass
			# frappe.throw("Employee cannot reports to himself")
		if self.user_id == self.exit_manager:
			pass
			# frappe.throw("Employee cannot reports to himself")
		 	
	def validate_fields(self):
		for data_field in self.meta.get_data_fields():
			data = self.get(data_field.fieldname)
			data_field_options = data_field.get("options")

			if data_field_options == "PAN":
				self.afs_validate_pan_number(data, throw=True)

			if data_field_options == "Aadhar":
				self.afs_validate_aadhar_number(data, throw=True)


	def afs_validate_pan_number(self ,pan_number, throw=False):
		if not pan_number:
			return False

		pan = pan_number.strip()
		match = PAN_NUMBER_PATTERN.match(pan_number)
		if not match and throw:
			frappe.throw(
				frappe._("{0} is not a valid PAN Number").format(pan_number), frappe.InvalidPhoneNumberError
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


	def inactive_employees_lwd_blank(self):
		if self.status == 'Inactive' and not self.relieving_date:
			frappe.throw("System not Allow Without LWD Date")

	
	


	# def update_employee_resignation(self):
	# 	ignore_permissions= True
	# 	if self.l1_manager:
	# 		docs = frappe.db.exists("Employee Resignation", {'employee': self.name})
	# 		if docs:
	# 			resignation = frappe.get_doc("Employee Resignation", docs)
	# 			resignation.db_set("l1_manager", self.l1_manager)
	# 			resignation.db_set("l1_manager_name", self.reports_to_name)

	# 	if self.l2_manager:
	# 		docs = frappe.db.exists("Employee Resignation", {'employee': self.name})
	# 		if docs:
	# 			resignation = frappe.get_doc("Employee Resignation", docs)
	# 			resignation.db_set("l2_manager", self.l2_manager)
	# 			resignation.db_set("l2_manager_name", self.l2_manager_name)

	# 	if self.hr_manager:
	# 		docs = frappe.db.exists("Employee Resignation", {'employee': self.name})
	# 		if docs:
	# 			resignation = frappe.get_doc("Employee Resignation", docs)
	# 			resignation.db_set("hr_manager", self.hr_manager)				
	# 			resignation.db_set("hr_manager_name", self.hr_manager_name)				
				

	# def create_holiday_user_permission(self):
	# 	ignore_permissions= True
	# 	if self.user_id:
	# 		if self.holiday_list:
	# 			holiday_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Holiday List", "for_value": self.holiday_list, "user": self.user_id})
	# 			if not holiday_user_permission_exists:
	# 				doc = frappe.get_doc(
	# 					dict(
	# 						doctype="User Permission",
	# 						user = self.user_id,
	# 						allow="Holiday List",
	# 						for_value= self.holiday_list,
	# 						is_default=0,
	# 						applicable_for=None,
	# 						apply_to_all_doctypes=1,
	# 						hide_descendants=0,
	# 					)).insert(ignore_permissions=ignore_permissions)

	def create_userid_branch_permission(self):
		ignore_permissions= True
		if self.branch:
			if self.user_id:
				brach_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Branch", "for_value": self.branch, "user": self.user_id})
				if not brach_user_permission_exists:
					doc = frappe.get_doc(
						dict(
							doctype="User Permission",
							user=self.user_id,
							allow="Branch",
							for_value=self.branch,
							is_default=0,
							applicable_for=None,
							apply_to_all_doctypes=1,
							hide_descendants=0,
						)).insert(ignore_permissions=ignore_permissions)

	def create_l1_manager_user_permission(self):
		ignore_permissions= True
		if self.l1_manager:
			brach_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Branch", "for_value": self.branch, "user": self.l1_manager})
			if not brach_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=self.l1_manager,
						allow="Branch",
						for_value=self.branch,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)

			company_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Company", "for_value": self.company, "user": self.l1_manager})
			if not company_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=self.l1_manager,
						allow="Company",
						for_value=self.company,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)

	def create_l2_manager_user_permission(self):
		ignore_permissions= True
		if self.l2_manager:
				brach_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Branch", "for_value": self.branch, "user": self.l2_manager})
				if not brach_user_permission_exists:
					doc = frappe.get_doc(
						dict(
							doctype="User Permission",
							user=self.l2_manager,
							allow="Branch",
							for_value=self.branch,
							is_default=0,
							applicable_for=None,
							apply_to_all_doctypes=1,
							hide_descendants=0,
						)).insert(ignore_permissions=ignore_permissions)

				company_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Company", "for_value": self.company, "user": self.l2_manager})
				if not company_user_permission_exists:
					doc = frappe.get_doc(
						dict(
							doctype="User Permission",
							user=self.l2_manager,
							allow="Company",
							for_value=self.company,
							is_default=0,
							applicable_for=None,
							apply_to_all_doctypes=1,
							hide_descendants=0,
						)).insert(ignore_permissions=ignore_permissions)

	def create_hr_manager_user_permission(self):
		ignore_permissions= True
		if self.hr_manager:
			brach_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Branch", "for_value": self.branch, "user": self.hr_manager})
			if not brach_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=self.hr_manager,
						allow="Branch",
						for_value=self.branch,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)

			company_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Company", "for_value": self.company, "user": self.hr_manager})
			if not company_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=self.hr_manager,
						allow="Company",
						for_value=self.company,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)

			state_user_permission_exists = frappe.db.exists("User Permission", {"allow": "State", "for_value": self.state, "user": self.hr_manager})
			if not state_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=self.hr_manager,
						allow="State",
						for_value=self.state,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)

			# zone_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Zone", "for_value": self.zone, "user": self.hr_manager})
			# if not zone_user_permission_exists:
			# 	doc = frappe.get_doc(
			# 		dict(
			# 			doctype="User Permission",
			# 			user=self.hr_manager,
			# 			allow="Zone",
			# 			for_value=self.zone,
			# 			is_default=0,
			# 			applicable_for=None,
			# 			apply_to_all_doctypes=1,
			# 			hide_descendants=0,
			# 		)).insert(ignore_permissions=ignore_permissions)						

	def create_exit_manager_user_permission(self):
		ignore_permissions= True
		if self.exit_manager:
			brach_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Branch", "for_value": self.branch, "user": self.exit_manager})
			if not brach_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=self.exit_manager,
						allow="Branch",
						for_value=self.branch,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)

			company_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Company", "for_value": self.company, "user": self.exit_manager})
			if not company_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=self.exit_manager,
						allow="Company",
						for_value=self.company,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)														


	def validation_prevent_previous_relieving_date(self):
		try:
			if self.resignation_letter_date and self.relieving_date:
				if type(self.resignation_letter_date) != str:
					resignation_letter_date = self.resignation_letter_date
				else:
					resignation_letter_date = datetime.strptime(self.resignation_letter_date, "%Y-%m-%d").date()

				if type(self.relieving_date) != str:
					relieving_date = self.relieving_date
				else:	
					relieving_date = datetime.strptime(self.relieving_date, "%Y-%m-%d").date()

				if relieving_date < resignation_letter_date:
					frappe.throw("Relieving Date cannot be earlier than the Resignation Date")
		except Exception as e:
			raise e 


	def on_update(self):
		# self.update_nsm_model()
		if self.user_id:
			self.update_user()
			self.update_user_permissions()
		self.reset_employee_emails_cache()
		self.create_l1_manager_employee_user_permission()
		self.create_l2_manager_employee_user_permission()
		self.create_hr_manager_employee_user_permission()
		self.create_exit_manager_employee_user_permission()

	def create_l1_manager_employee_user_permission(self):
		ignore_permissions= True
		if self.l1_manager:
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": self.name, "user": self.l1_manager})
			if not employee_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=self.l1_manager,
						allow="Employee",
						for_value=self.name,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)

	def create_l2_manager_employee_user_permission(self):
		ignore_permissions= True
		if self.l2_manager:
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": self.name, "user": self.l2_manager})
			if not employee_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=self.l2_manager,
						allow="Employee",
						for_value=self.name,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)

	def create_hr_manager_employee_user_permission(self):
		ignore_permissions= True
		if self.hr_manager:
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": self.name, "user": self.hr_manager})
			if not employee_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=self.hr_manager,
						allow="Employee",
						for_value=self.name,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)

	def create_exit_manager_employee_user_permission(self):
		ignore_permissions= True
		if self.exit_manager:
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": self.name, "user": self.exit_manager})
			if not employee_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=self.exit_manager,
						allow="Employee",
						for_value=self.name,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)

	def name_validation(self):
		# Fields to check
		fields_to_check = {
			"Name as per Aadhar": self.name_as_per_aadhar,
			"First Name": self.first_name,
			"Middle Name": self.middle_name,
			"Last Name": self.last_name,
			"Father's Name": self.fathers_name,
			"Emergency Contact Name": self.person_to_be_contacted
		}
		pattern = re.compile("^[A-Za-z ]+$")

		for field_label, value in fields_to_check.items():
			if value and not pattern.match(value):
				frappe.throw(f"{field_label} should not contain digits or special characters.")

def after_insert_emp(doc, method=None):
	try:
		if frappe.flags.get("skip_bereavement_allocation"):
			return

		today = getdate(nowdate())

		# 1️⃣ Always create Bereavement Leave allocation (5 days)
		if not frappe.db.exists(
			"Leave Allocation",
			{"employee": doc.name, "leave_type": "Bereavement Leave", "docstatus": ("!=", 2)}
		):
			alloc = frappe.new_doc("Leave Allocation")
			alloc.employee = doc.name
			alloc.employee_name = doc.employee_name
			alloc.leave_type = "Bereavement Leave"
			alloc.company = doc.company
			alloc.from_date = getdate(doc.date_of_joining) if doc.date_of_joining else today
			alloc.to_date = datetime(today.year, 12, 31).date()
			alloc.new_leaves_allocated = 5
			alloc.total_leaves_allocated = 5
			alloc.insert(ignore_permissions=True)
			alloc.submit()

		# 2️⃣ For probation employees, assign probation leave policy
		if doc.confirmation_status in ["On Probation"]:  # adjust field name if different
			year = getdate(doc.date_of_joining).year if doc.date_of_joining else today.year
			from_date = getdate(f"{year}-01-01")
			to_date = getdate(f"{year}-12-31")

			leave_period_name = frappe.db.get_value(
				"Leave Period",
				{"from_date": from_date, "to_date": to_date, "company": doc.company},
				"name"
			)

			if not leave_period_name:
				frappe.throw(f"No Leave Period found for {year} and company {doc.company}")

			leave_period_doc = frappe.get_doc("Leave Period", leave_period_name)

			# Check if already assigned
			if not frappe.db.exists(
				"Leave Policy Assignment",
				{"employee": doc.name, "leave_policy": "HR-LPOL-2024-00002", "docstatus": ("!=", 2)}
			):
				policy_assign = frappe.new_doc("Leave Policy Assignment")
				policy_assign.employee = doc.name
				policy_assign.leave_policy = "HR-LPOL-2024-00002"  # Probation Policy
				policy_assign.carry_forward = 1
				policy_assign.assignment_based_on = "Leave Period"
				policy_assign.leave_period = leave_period_doc.name
				policy_assign.effective_from = getdate()
				policy_assign.effective_to = leave_period_doc.to_date
				policy_assign.insert(ignore_permissions=True)
				policy_assign.submit()

		frappe.db.commit()
		frappe.msgprint(f"SUCCESSFULLY Leave Allocations/Policies created for {doc.employee_name}")

	except Exception as e:
		frappe.log_error(frappe.get_traceback(), "Leave Allocation Hook Error")
		frappe.throw(f"Error while creating leave allocation: {e}")


# Rename Document Name
def on_after_insert(doc, method):
	job_offer_list = frappe.get_all("Job Offer", filters={"job_applicant": doc.job_applicant})
	if job_offer_list:
		for i in job_offer_list:
			new_name = "OAV_"+doc.name
			job_offer_doc = frappe.get_doc("Job Offer", i.name)
			rename_doc(doc=job_offer_doc,  new=new_name, force=True)


def before_validate(doc,method):
	if doc:
		if doc.user_id:
			user_permission_list = frappe.get_all("User Permission" , filters={"user":doc.user_id , "allow":"Branch"})
			for users in user_permission_list:
				frappe.delete_doc("User Permission", users.name, ignore_permissions =True)


		hr_manager = frappe.db.get_value("Employee",{'name':doc.get('name')},"hr_manager")
		if hr_manager != doc.get('hr_manager'):
			k = doc.previous_hr_manager = hr_manager
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": doc.name, "user": k})
			if employee_user_permission_exists:
				user_permission_name = frappe.db.get_value("User Permission", dict(user=doc.get('previous_hr_manager'), allow="Employee", for_value=doc.get('name')))
				frappe.delete_doc("User Permission", user_permission_name, ignore_permissions =True)
		

		l1_manager = frappe.db.get_value("Employee",{'name':doc.get('name')},"l1_manager")
		if l1_manager != doc.get('l1_manager'):
			x = doc.previous_l1_manager = l1_manager
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": doc.name, "user": x})
			if employee_user_permission_exists:
				user_permission_name = frappe.db.get_value("User Permission", dict(user=doc.get('previous_l1_manager'), allow="Employee", for_value=doc.get('name')))
				frappe.delete_doc("User Permission", user_permission_name, ignore_permissions =True)



		l2_manager = frappe.db.get_value("Employee",{'name':doc.get('name')},"l2_manager")
		if l2_manager != doc.get('l2_manager'):
			y = doc.previous_l2_manager = l2_manager
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": doc.name, "user": y})
			if employee_user_permission_exists:
				user_permission_name = frappe.db.get_value("User Permission", dict(user=doc.get('previous_l2_manager'), allow="Employee", for_value=doc.get('name')))
				frappe.delete_doc("User Permission", user_permission_name, ignore_permissions =True)


		exit_manager = frappe.db.get_value("Employee",{'name':doc.get('name')},"exit_manager")
		if exit_manager != doc.get('exit_manager'):
			z = doc.previous_exit_manager = exit_manager
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": doc.name, "user": z})
			if employee_user_permission_exists:
				user_permission_name = frappe.db.get_value("User Permission", dict(user=doc.get('previous_exit_manager'), allow="Employee", for_value=doc.get('name')))
				frappe.delete_doc("User Permission", user_permission_name, ignore_permissions =True)

	if doc.get('abbreviates'):
		employee_confirmation_abbreviates = get_employee_confirmation_abbreviates() 
		if len(employee_confirmation_abbreviates) > 0 :
			if doc.get('abbreviates') in employee_confirmation_abbreviates and doc.get('confirmation_status') != 'Confirmed':
				doc.confirmation_status = 'Confirmed'
				doc.final_confirmation_date = nowdate()

	if doc.get('job_requisition'):
		job_requisition_doc = frappe.get_doc("Job Requisition", doc.get('job_requisition'))
		doc.custom_requested_by_name = job_requisition_doc.requested_by_name
		doc.custom_requested_by_email = frappe.get_value("Employee", job_requisition_doc.requested_by, "personal_email")
	# doc.age = calculate_age(doc)


def on_update(doc,method=None):
	try:
		ignore_permissions= True
		if doc.get('hr_manager'):
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": doc.name, "user": doc.get('hr_manager')})
			if not employee_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=doc.get('hr_manager'),
						allow="Employee",
						for_value=doc.name,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)												
		
		if doc.get('l1_manager'):
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": doc.name, "user": doc.get('l1_manager')})
			if not employee_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=doc.get('l1_manager'),
						allow="Employee",
						for_value=doc.name,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)
		
		if doc.get('l2_manager'):
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": doc.name, "user": doc.get('l2_manager')})
			if not employee_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=doc.get('l2_manager'),
						allow="Employee",
						for_value=doc.name,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)
		
		
		
		if doc.get('exit_manager'):
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": doc.name, "user": doc.get('exit_manager')})
			if not employee_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=doc.get('exit_manager'),
						allow="Employee",
						for_value=doc.name,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)
				

	except Exception as e:
		frappe.error_log(e)

	

@frappe.whitelist()
def get_employee_code(user):
	emp_list = frappe.get_all("Employee" , filters={"user_id" : user}, fields="*")
	if len(emp_list) > 0:
		return emp_list[0].name, emp_list[0].employee_name 

@frappe.whitelist()
def get_employee_confirmation_abbreviates():
	vastu_settings = frappe.get_doc("Vastu Settings","Vastu Settings")
	if vastu_settings.get('employee_confirmation_abbreviates'):
		employee_confirmation_abbreviates = [ row.get('abbreviates') for row in vastu_settings.get('employee_confirmation_abbreviates')]
		return employee_confirmation_abbreviates

@frappe.whitelist()
def get_user_id(employee):
	if employee:
		user_id = frappe.db.get_value("Employee",{'name':employee},"user_id")
		return user_id if user_id else False
	
@frappe.whitelist()
def get_branch(branch,company):
	if branch and company:
		branch_doc = frappe.get_doc("Branch",branch)
		if branch_doc:
			for entity in branch_doc.get('custom_entity_manager'):
				if entity.get('company') == company:
					return entity.get('cost_center')

@frappe.whitelist()
def get_reports_to(user):
	if user:
		employee_doc = frappe.get_doc("Employee",{'user_id':user},"name")
		if employee_doc:
			return employee_doc.get('name')

@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def role_wise_users(doctype, txt, searchfield, start, page_len, filters, as_dict=False):
    
	users = frappe.db.sql("""
				SELECT DISTINCT usr.name ,usr.full_name 
				FROM tabUser usr
				INNER JOIN `tabHas Role` role
				ON usr.name = role.parent
				where role.role ='{role}' AND role.parenttype='{parenttype}' AND usr.enabled = "1" AND usr.full_name like %(txt)s
				LIMIT %(start)s, %(page_len)s
			""".format(**{
				'key': searchfield,
				'mcond': get_match_cond(doctype),
				'role': filters.get('role'),
				'parenttype': "User",	
        	}), {
						'txt': "%{}%".format(txt),
						'_txt': txt.replace("%", ""),
						'start': start,
						'page_len': page_len
                            })


	return users




@frappe.whitelist()
def calculate_age_of_employee(date_of_birth):
	try:
		if date_of_birth != None:
			todays_datetime = datetime.now()
			start_date = todays_datetime.date()
			difference  = start_date - getdate(date_of_birth)
			years = int((difference.days + difference.seconds/86400)/365.2425)
			age = "{0}".format(years)
			return age
	except Exception as e:
		frappe.error_log(e)


@frappe.whitelist()
def get_pre_joining_data(data=None):
	if data:
		doc = frappe.get_doc("Employee Pre Joining", data)
		return doc		
	


@frappe.whitelist()
def get_department(sub_department):
	get_department = frappe.db.get_value('Department', {'name':sub_department}, 'parent_department')
	if get_department:
		return get_department
	else:
		pass


@frappe.whitelist()
def get_holiday(state):
	get_holiday = frappe.get_all('Holiday List', filters={'custom_state':state})
	if get_holiday:
		return get_holiday[0].name
	else:
		return ""


# @frappe.whitelist()
# def get_hr_manager(zone):
# 	zone_doc = frappe.get_doc("Zone" ,zone)
# 	if not zone_doc.entity_manager:
# 		return "","",""
# 	for i in zone_doc.entity_manager:
# 		user_name = frappe.get_value("Employee",i.manager,"user_id")
# 		user_code = i.manager
# 		user_names = i.manager_name
# 		return user_name , user_code , user_names

@frappe.whitelist()
def get_hr_manager(state):
	zone_doc = frappe.get_doc("State" ,state)
	if not zone_doc.entity_manager:
		return "","",""
	for i in zone_doc.entity_manager:
		user_name = frappe.get_value("Employee",i.manager,"user_id")
		user_code = i.manager
		user_names = i.manager_name
		return user_name , user_code , user_names
        

@frappe.whitelist()
def set_user_permissions(holiday_list, user_id):
	if not frappe.db.exists('User Permission', {'user':user_id,'allow':'Holiday List', 'for_value':holiday_list}):
		if frappe.db.exists('User Permission', {'user':user_id,'allow':'Holiday List'}):
			get_doc = frappe.get_doc('User Permission', {'user':user_id, 'allow':'Holiday List'})
			frappe.db.sql("""delete from `tabUser Permission` where name = '{0}' """.format(get_doc.name))
			frappe.db.commit()
		# else:
			new_doc = frappe.new_doc('User Permission')
			new_doc.user = user_id
			new_doc.allow = 'Holiday List'
			new_doc.for_value = holiday_list
			new_doc.apply_to_all_doctypes = 1
			frappe.db.commit()
			new_doc.save(ignore_permissions=True)
	else:
		pass


@frappe.whitelist()
def set_owner_name(owner):
	get_name = frappe.get_value('User', {'email':owner}, 'full_name')
	if get_name:
		return get_name