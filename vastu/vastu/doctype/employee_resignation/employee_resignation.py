# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import add_days,nowdate, today
from frappe.model.mapper import get_mapped_doc
from dateutil import relativedelta
from datetime import datetime,  date, timedelta





class EmployeeResignation(Document):
	def before_insert(self):
		if frappe.db.exists("Employee Resignation",{"employee":self.employee}):
			emp_resignation = frappe.db.exists("Employee Resignation",{"employee":self.employee})
			emp_doc = frappe.get_doc("Employee Resignation",emp_resignation)
			if emp_doc.workflow_state not in ["Withdrawn","Retain","Rejected","Cancelled","Closed"]:
				frappe.throw("Employee Resignation already Created for <b>{0}-{1}</b>".format(self.employee_name, self.employee))

	def validate(self):
		self.validate_user_status()
		self.validate_workflow_state_user_status()
		self.prevent_save()
		if self.for_self == 1 and self.declaration !=1:
			frappe.throw("Please check confirmation")

		# if self.custom_early_relieving_date:
		# 	if not (self.resignation_date <= self.custom_early_relieving_date <= self.expected_relieving_date):
		# 		resignation_date = datetime.strptime(str(self.resignation_date), "%Y-%m-%d").strftime("%d-%m-%y")
		# 		expected_relieving_date = datetime.strptime(str(self.expected_relieving_date), "%Y-%m-%d").strftime("%d-%m-%y")

		# 		frappe.throw(
		# 			("Early Relieving Date must be between Resignation Date ({0}) and Expected Relieving Date ({1})")
		# 			.format(resignation_date, expected_relieving_date)
		# 		)

		if self.for_self == 1 and not self.upload_undertaking:
			frappe.throw("Please upload Undertaking")

		# self.check_resignation_already_exists()

		if self.workflow_state == 'Pending With L1':
			self.l1 = 1

		if self.workflow_state == 'Pending With L2':
			self.l2 = 1

		if self.workflow_state == 'Pending With HR':
			self.hr = 1		

		if self.workflow_state in ['Pending With L1','Pending With L2','Pending With HR','Submitted']:

			if frappe.session.user == self.l1_manager:
				if self.workflow_state == 'Pending With L2':
					if not self.resignation_type:
						frappe.throw("Value missing for Employee Resignation : Resignation Type")
						
					if not self.reason_of_separation:
						frappe.throw("Value missing for Employee Resignation : Reason of Separation")

					if not self.future_hire:
						frappe.throw("Value missing for Employee Resignation : Future Hire")

					if not self.approved_relieving_date:
						frappe.throw("Value missing for Employee Resignation : Approved Relieving Date")			

					if not self.waive_off:
						frappe.throw("Value missing for Employee Resignation : Notice Period Waive off")			


			if frappe.session.user == self.l2_manager:
				if self.workflow_state == 'Pending With HR':
					if not self.resignation_type:
						frappe.throw("Value missing for Employee Resignation : Resignation Type")

					if not self.reason_of_separation:
						frappe.throw("Value missing for Employee Resignation : Reason of Separation")

					if not self.future_hire:
						frappe.throw("Value missing for Employee Resignation : Future Hire")

					if not self.approved_relieving_date:
						frappe.throw("Value missing for Employee Resignation : Approved Relieving Date")

					if not self.waive_off:
						frappe.throw("Value missing for Employee Resignation : Notice Period Waive off")							

			if type(self.expected_relieving_date) != str:
				expected_relieving_date = self.expected_relieving_date
			else:
				expected_relieving_date = datetime.strptime(self.expected_relieving_date, "%Y-%m-%d").date()

			if type(self.approved_relieving_date) != str:
				approved_relieving_date = self.approved_relieving_date
			else:		
				approved_relieving_date = datetime.strptime(self.approved_relieving_date, "%Y-%m-%d").date()


			if frappe.session.user != self.user_id:
				if approved_relieving_date < expected_relieving_date:
					total_days = approved_relieving_date - expected_relieving_date
					if self.waive_off == "No":
						if total_days.days != 0:	
							self.recover_days = abs(total_days.days)
						else:
							self.recover_days = 0
					else :
						self.recover_days = 0
				else:
					self.recover_days = '0'

			if type(self.resignation_date) != str:
				resignation_date = self.resignation_date
			else:
				resignation_date = datetime.strptime(self.resignation_date, "%Y-%m-%d").date()

			if type(self.approved_relieving_date) != str:
				approved_relieving_date = self.approved_relieving_date
			else:		
				approved_relieving_date = datetime.strptime(self.approved_relieving_date, "%Y-%m-%d").date()

			if frappe.session.user == self.l1_manager or frappe.session.user == self.l2_manager or frappe.session.user == self.hr_manager:
				if resignation_date > approved_relieving_date:
					frappe.throw("Approved Relieving Date cannot be earlier than the Resignation Date")


			

		# emp_doc =frappe.get_doc("Employee", self.employee) 
		# emp_doc.status =  "Resigned"
		# emp_doc.resignation_letter_date =  self.resignation_date
		# emp_doc.save(ignore_permissions=True)
		# frappe.db.commit()

		emp_docs =frappe.get_doc("Employee", self.employee)  
		if self.workflow_state == "Withdrawn":
			frappe.db.set_value("Employee", self.employee, "resignation_letter_date", None)
			frappe.db.set_value("Employee", self.employee, "relieving_date", None)
			emp_docs.db_set("status", "Active")

		if self.workflow_state == "Retain":
			frappe.db.set_value("Employee", self.employee, "resignation_letter_date", None)
			frappe.db.set_value("Employee", self.employee, "relieving_date", None)
			emp_docs.db_set("status", "Active")

		if self.workflow_state == "Rejected":
			frappe.db.set_value("Employee", self.employee, "resignation_letter_date", None)
			frappe.db.set_value("Employee", self.employee, "relieving_date", None)
			emp_docs.db_set("status", "Active")

		if self.workflow_state == "Closed":
			frappe.db.set_value("Employee", self.employee, "resignation_letter_date", None)
			frappe.db.set_value("Employee", self.employee, "relieving_date", None)
			emp_docs.db_set("status", "Active")	
			user_doc = frappe.get_doc("User",emp_docs.user_id)
			if user_doc.enabled == 0:
				user_doc.db_set("enabled", 1)	

		frappe.db.commit()

	
	def validate_user_status(self):
		user = frappe.session.user
		if self.workflow_state in ['Pending With L1','Pending With L2','Pending With HR'] and user != self.user_id:
			emp_status = frappe.get_value("Employee",{'user_id':user},'status')
			if emp_status == 'Resigned':
				frappe.throw("You cannot <b>Approve</b> since your Status is Resigned")

		if self.workflow_state == 'Rejected' and user != self.user_id:
			emp_status = frappe.get_value("Employee",{'user_id':user},'status')
			if emp_status == 'Resigned':
				frappe.throw("You cannot <b>Reject</b> since your Status is Resigned")	
				
		if self.workflow_state == 'Retain' and user != self.user_id:
			emp_status = frappe.get_value("Employee",{'user_id':user},'status')
			if emp_status == 'Resigned':
				frappe.throw("You cannot <b>Retain</b> since your Status is Resigned")			

	def validate_workflow_state_user_status(self):
		 
		user = frappe.session.user
		if self.hr_manager == user and self.workflow_state == 'Submitted (Via System)':
			emp_doc = frappe.get_doc("Employee",self.employee)
			emp_doc.db_set("status",'Resigned')
			emp_doc.db_set("relieving_date", self.approved_relieving_date)
			user_doc = frappe.get_doc("User",emp_doc.user_id)
			user_doc.db_set("enabled", 1)
			frappe.db.commit()

		if type(self.expected_relieving_date) != str:
			expected_relieving_date = self.expected_relieving_date
			print("expected_relieving_date",expected_relieving_date)
		else:
			expected_relieving_date = datetime.strptime(self.expected_relieving_date, "%Y-%m-%d").date()

		if type(self.approved_relieving_date) != str:
			approved_relieving_date = self.approved_relieving_date
			print("approved_relieving_date",approved_relieving_date)
		else:		
			approved_relieving_date = datetime.strptime(self.approved_relieving_date, "%Y-%m-%d").date()

			# if approved_relieving_date < expected_relieving_date:
					
			# 	total_days = approved_relieving_date - expected_relieving_date
			# 	if total_days.days != 0:	
			# 		self.recover_days = abs(total_days.days)
			# 	else:
			# 		self.recover_days = 0
			# else:
			# 	self.recover_days = '0'
			if approved_relieving_date < expected_relieving_date:
				 
				total_days = approved_relieving_date - expected_relieving_date
				if self.waive_off == "No":
					if total_days.days != 0:	
						self.recover_days = abs(total_days.days)
					else:
						self.recover_days = '0'
				else :
					self.recover_days = '0'
			else:
				self.recover_days = '0'


	def prevent_save(self):
		if self.is_new():
			if self.l1_manager == frappe.session.user and self.user_id != frappe.session.user:
				frappe.throw("You do not have Rights to Raise Resignation for other Employees")

			if self.l2_manager == frappe.session.user and self.user_id != frappe.session.user:
				frappe.throw("You do not have Rights to Raise Resignation for other Employees")	


	def on_cancel(self):
		emp_docs =frappe.get_doc("Employee", self.employee)  
		if self.workflow_state == "Cancelled":
			frappe.db.set_value("Employee", self.employee, "resignation_letter_date", None)
			frappe.db.set_value("Employee", self.employee, "relieving_date", None)
			emp_docs.db_set("status", "Active")
		frappe.db.commit()


	def after_insert(self):
		# If HR Manager Raise Resignation of Employee
		emp_doc =frappe.get_doc("Employee", self.employee) 
		emp_doc.status =  "Resigned"
		emp_doc.resignation_letter_date =  self.resignation_date
		emp_doc.save(ignore_permissions=True)
		emp_doc = frappe.get_doc("Employee", self.employee)
		if emp_doc.hr_manager == frappe.session.user:
			self.workflow_state = "Submitted"
			self.docstatus = 1
			

		if self.employee:
			employee_doc = frappe.get_doc("Employee",self.employee)
			if employee_doc.get('notice_number_of_days'):
				self.notice_days = int(employee_doc.get('notice_number_of_days'))
				self.calculate_expected_relieving_date()
			else:
				if employee_doc.get('confirmation_status') == "Confirm":
					self.notice_days = frappe.db.get_single_value("HR Templates Settings", "confirm_employee_notice_days")
					self.calculate_expected_relieving_date()
				else:
					self.notice_days = frappe.db.get_single_value("HR Templates Settings", "probation_employee_notice_days")
					self.calculate_expected_relieving_date()
			self.applied_role = self.get_applied_role()
			self.save()
			frappe.db.commit()

	def calculate_expected_relieving_date(self):
		self.expected_relieving_date = add_days(self.resignation_date,self.notice_days)

	def get_applied_role(self):
		if "HR Manager" in frappe.get_roles(frappe.session.user) and self.hr_manager==frappe.session.user: 
			return "HR"
		elif "L2 Manager" in frappe.get_roles(frappe.session.user) and self.l2_manager==frappe.session.user:
			return "L2"
		elif "L1 Manager" in frappe.get_roles(frappe.session.user) and self.l1_manager==frappe.session.user:
			return "L1"
		else: 
			return "employee"

	def check_resignation_already_exists(self):
		employee_resignation = frappe.db.get_value("Employee Resignation",{'employee':self.get('employee')},"name")
		if employee_resignation:
			frappe.throw("Resignation already applied for {0}".format(self.get('employee')))

	def on_submit(self):
		try:
			employee_doc = frappe.get_doc("Employee",self.employee)
			if employee_doc:
				employee_doc.relieving_date = self.approved_relieving_date

				if self.reason_of_leaving:
					employee_doc.reason_for_leaving = self.reason_of_leaving
				employee_doc.save()
				boarding_begins_on = add_days(self.approved_relieving_date, -30)
		except Exception as e:
			raise e
    
	def on_update_after_submit(self):
		employee_doc = frappe.get_doc("Employee",self.employee)
		if employee_doc:
			employee_doc.relieving_date = self.approved_relieving_date
			employee_doc.save()
		
		if type(self.expected_relieving_date) != str:
			expected_relieving_date = self.expected_relieving_date
		else:
			expected_relieving_date = datetime.strptime(self.expected_relieving_date, "%Y-%m-%d").date()

		if type(self.approved_relieving_date) != str:
			approved_relieving_date = self.approved_relieving_date
		else:
			approved_relieving_date = datetime.strptime(self.approved_relieving_date, "%Y-%m-%d").date()

		if approved_relieving_date < expected_relieving_date:
			 
			total_days = approved_relieving_date - expected_relieving_date
			x = abs(total_days.days)
			if self.waive_off == "No":
				if total_days.days != 0:
					self.db_set('recover_days',x)	
				else:
					self.db_set('recover_days',0)
			else :
				self.recover_days = 0
		else:
			self.recover_days = '0'


		if type(self.resignation_date) != str:
				resignation_date = self.resignation_date
		else:
			resignation_date = datetime.strptime(self.resignation_date, "%Y-%m-%d").date()

		if type(self.approved_relieving_date) != str:
			approved_relieving_date = self.approved_relieving_date
		else:		
			approved_relieving_date = datetime.strptime(self.approved_relieving_date, "%Y-%m-%d").date()

		if frappe.session.user == self.hr_manager:
			if resignation_date > approved_relieving_date:
				frappe.throw("Approved Relieving Date cannot be earlier than the Resignation Date")


@frappe.whitelist(allow_guest=True)
def validate_employee(employee):
	if employee:
		user_id = frappe.db.get_value("Employee",{'name':employee},"user_id")
		return user_id if user_id else False

# @frappe.whitelist(allow_guest=True)
# def download_file():
# 	undertaking_template = frappe.db.get_single_value("HR Templates Settings", "undertaking_template")
# 	if undertaking_template:
# 		return undertaking_template
	
@frappe.whitelist(allow_guest=True)
def download_file(employee_id: str):
    # Fetch employee company
    company = frappe.db.get_value("Employee", employee_id, "company")

    if not company:
        frappe.throw("Employee not found or company not set")

    if company == "Vastu Housing Finance Corporation Limited":
        undertaking_template = frappe.db.get_single_value("HR Templates Settings", "undertaking_template_vhfc")
    else:
        undertaking_template = frappe.db.get_single_value("HR Templates Settings", "undertaking_template_vfipl")

    return undertaking_template

@frappe.whitelist(allow_guest=True)
def validate_employee(employee):
	if employee:
		user_id = frappe.db.get_value("Employee",{'name':employee},"user_id")
		return user_id if user_id else False

@frappe.whitelist(allow_guest=True)
def expected_relieving_date(resignation_date,employee):
	if employee:
		employee_doc = frappe.get_doc("Employee",employee)
		if employee_doc.get('notice_number_of_days'):
			notice_days = int(employee_doc.get('notice_number_of_days'))
			expected_relieving_date = add_days(resignation_date,notice_days)
			return expected_relieving_date
		else:
			if employee_doc.get('confirmation_status') == "Confirm":
				notice_days = frappe.db.get_single_value("HR Templates Settings", "confirm_employee_notice_days")
				expected_relieving_date = add_days(resignation_date,notice_days)
				return expected_relieving_date
			else:
				notice_days = frappe.db.get_single_value("HR Templates Settings", "probation_employee_notice_days")
				expected_relieving_date = add_days(resignation_date,notice_days)
				return expected_relieving_date
	else:
		expected_relieving_date = add_days(nowdate(),90)
		return expected_relieving_date

@frappe.whitelist(allow_guest=True)
def create_employee_separation(employee , boarding_begins_on=None):
	emp_resignation =frappe.get_doc("Employee Resignation", employee)
	if employee:
		employee_doc = frappe.get_doc("Employee",emp_resignation.employee)
		employee_separation_template = frappe.db.get_value("Employee Separation Template",{"company":employee_doc.get('company'),"designation":employee_doc.get('designation'),
			"department":employee_doc.get('department')},"name")


		employee_separation = frappe.new_doc("Employee Separation")
		employee_separation.employee = employee_doc.name
		employee_separation.employee_name = employee_doc.get('employee_name')
		employee_separation.department = employee_doc.get('department')
		employee_separation.designation = employee_doc.get('designation')
		employee_separation.employee_grade = employee_doc.get('grade')
		employee_separation.company = employee_doc.get('company')
		employee_separation.boarding_begins_on = today()
		employee_separation.custom_relieving_date = emp_resignation.approved_relieving_date 
		
		if employee_separation_template:
			employee_separation_doc = frappe.get_doc("Employee Separation Template",employee_separation_template)
			if employee_separation_doc:
				if employee_separation_doc.get('activities'):
					for activity in employee_separation_doc.get('activities'):
						employee_separation.append("activities",{
							'activity_name':activity.get('activity_name'),
							'role':activity.get('role'),
							'user': activity.get('user'),
							'required_for_employee_creation':activity.get('required_for_employee_creation'),
							'description':activity.get('description'),
							'task_weight':activity.get('task_weight'),
							'begin_on':activity.get('begin_on'),
							'duration':activity.get('duration'),
						})
					employee_separation.employee_separation_template = employee_separation_doc.get('name')
					employee_separation.save()

		employee_separation.save()
		frappe.db.commit()
		return employee_separation.name


@frappe.whitelist()
def record_employee_absconding(source_name, target_doc=None):
	if not frappe.db.get_value("Employee Absconding", {"name":"source_name"}, "name"):
		target_doc = get_mapped_doc("Employee Resignation", source_name, {"Employee Resignation": {
				"doctype": "Employee Absconding",
				"field_map": {
					"employee": "employee",
				}
			},
		})
		return target_doc

@frappe.whitelist()
def force_assign_managers(doctype, docname, updates: dict):
    updates = frappe.parse_json(updates)
    doc = frappe.get_doc(doctype, docname)
    doc.update(updates)
    doc.db_update()  # updates fields directly, skips validate / workflow
    frappe.db.commit()
    return True
