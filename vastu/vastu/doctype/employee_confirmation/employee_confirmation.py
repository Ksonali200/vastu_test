# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import nowdate,getdate, today
from frappe.utils import add_months,add_days
from frappe.desk.form.utils import  add_comment
from frappe.model.naming import make_autoname
from datetime import datetime, date
from datetime import datetime,timedelta
import calendar
from hrms.hr.doctype.leave_application.leave_application import get_leave_details


class EmployeeConfirmation(Document):
	
	def autoname(self):
		prefix = "TMV_."+self.employee+".#"
		x = make_autoname(prefix)[0:-1]
		self.name = x

	def validate(self):
		self.validate_workflow()
		self.update_employee_confirmation()
		self.validate_confirmation()

	def validate_confirmation(self):
		emp_doc = frappe.get_doc("Employee", self.employee)
		if type(self.final_confirmation_date) == str:
			date = datetime.strptime(self.final_confirmation_date, "%Y-%m-%d").date()
		else:
			date = self.final_confirmation_date
		
		if getdate(date) < emp_doc.final_confirmation_date:
			frappe.throw("Employee confirmation not allowed prior to date")

	def update_employee_confirmation(self):
		 
		emp_doc = frappe.get_doc("Employee",self.employee)
		if self.confirmation_status == "Confirmed":
			if self.workflow_state == "Submitted":
				content = "Employee confirmation status updated to <b> confirmed </b>"
				emp_doc.confirmation_status = 'Confirmed'
				emp_doc.custom_probation_period  = 0
				emp_doc.notice_number_of_days  = 90
				emp_doc.save()
				add_comment("Employee",emp_doc.get('name'),content,frappe.session.user,frappe.session.user_fullname)
				frappe.db.commit()


	def validate_workflow(self):
		if self.workflow_state == "Draft" and not self.l1_additional_feedback:
			frappe.throw("L1 Additional Feedback is mandatory prior to <b> Approval From L2 </b>")

		# if self.workflow_state == "Pending With HR" and not self.l2_additional_feedback:
		# 	frappe.throw("L2 additional feedback is mandatory prior to <b> Approve </b>")

		if self.confirmation_status =="Extend":

			fields = ['key_achievement','functional_knowledge','discipline','externally_focused_customer_centric',
				'execution_excellence','ethical_transparent','engaging_inclusive'
			]

			for field in fields:
				if self.get(field) in ["1-Excellent / Exceeds Expectations at all times","2-Good & Exceeds Expectations sometimes"]:
					frappe.throw("In the Employee extension, positive ratings are not permitted to be submitted.")
		
		
	def after_insert(self):
		emp_doc = frappe.get_doc("Employee", self.employee)

		if emp_doc.hr_manager == frappe.session.user:
			self.workflow_state = "Submitted"
			self.db_set('workflow_state' , "Submitted")
			self.db_set('docstatus', 1)
			self.on_submit()
			self.save()
			self.update_employee_confirmation()
			
		 

			
	def before_insert(self):
		if self.employee:
			try:
				if frappe.flags.in_import or frappe.session.user == "Administrator":
					return
				
				employee_doc = frappe.get_doc("Employee",self.employee)
				allowed_confirmation_date = getdate(add_days(employee_doc.get('final_confirmation_date'),-30))

				if allowed_confirmation_date > getdate(nowdate()) and \
					"HR Manager" not in frappe.get_roles(frappe.session.user):
					frappe.throw("Employee confirmation not allowed prior to date <b> {0} </b>".format(employee_doc.get('final_confirmation_date')))

				if employee_doc.get('confirmation_status') == "Confirmed":
					frappe.throw("<b> {0} </b> is already confirmed Employee".format(self.employee_name))

				elif employee_doc.get('confirmation_status') != "Confirmed":

					

					if "HR Manager" in frappe.get_roles(frappe.session.user):
						
						hr_manager = employee_doc.get('hr_manager')
						if not hr_manager:
							frappe.throw("Employee confirmation not allowed to create due to <b> HR Manager not assigned </b>")
						else:
							if frappe.session.user != hr_manager:
								frappe.throw("Only L1 Manager/ HR Manager can create Employee Confirmation")
					
					elif "L1 Manager" in frappe.get_roles(frappe.session.user):
						
						l1_manager = self.get_user_id(employee_doc.get('reports_to'))
						if not l1_manager:
							frappe.throw("Employee confirmation not allowed to create due to <b> L1 Manager not assigned </b>")
						else:
							if frappe.session.user != l1_manager:
								frappe.throw("Only L1 Manager/ HR Manager can create Employee Confirmation")	
					else:
						frappe.throw("Only L1 Manager/ HR Manager can create Employee Confirmation")
			except Exception as e:
				raise e 

	def get_user_id(self,employee):
		if employee:
			user_id = frappe.db.get_value("Employee",{'name':employee},"user_id")
			return user_id if user_id else False


	def on_submit(self):
		 
		try:
			today_date = today()
			datetime_confimation = datetime.strptime(today_date, "%Y-%m-%d").date()
			self.db_set("final_confirmation_date",  datetime_confimation)
			 
			
			if  self.confirmation_status == "Confirmed":
				self.confirmed_leave_allocate()

			employee_doc = frappe.get_doc("Employee",self.employee)
			if employee_doc:
				if self.confirmation_status == "Extend":
					vastu_settings = frappe.get_doc("Vastu Settings","Vastu Settings")
					if vastu_settings:
						final_confirmation_date = add_months(employee_doc.get('final_confirmation_date'),
							vastu_settings.get('probation_extension'))
						employee_doc.final_confirmation_date = final_confirmation_date
						self.custom_confirmation_date_ = final_confirmation_date
						self.save()
						frappe.log_error("Final Confirmation Date",final_confirmation_date)
						frappe.log_error("Fromat 2",type(final_confirmation_date))
						frappe.log_error("Confirmation Date",employee_doc.final_confirmation_date)
						frappe.log_error("Fromat 1",type(employee_doc.final_confirmation_date))
						content = "Employee confirmation extented till <b> {0} </b>".format(final_confirmation_date)
						employee_doc.confirmation_status = 'Probation extended'
						employee_doc.save()
						add_comment("Employee",employee_doc.get('name'),content,frappe.session.user,frappe.session.user_fullname)
						frappe.db.commit()
				
		except Exception as e:
			frappe.log_error("Error while Set Date", e)
			raise e

	def confirmed_leave_allocate(self):
		emp_doc = frappe.get_doc("Employee", self.employee)
		confirmation_date = self.final_confirmation_date
		emp_doc.final_confirmation_date = confirmation_date
		emp_doc.save(ignore_permissions=True)
		company = emp_doc.company

		# 1️⃣ Get probation leave balance at confirmation date
		leave_data = get_leave_details(self.employee, confirmation_date)
		probation_leave = leave_data.get("leave_allocation", {}).get("Privilege Leave for Employees on Probation", {})
		unused_leaves = probation_leave.get("remaining_leaves", 0)

		# 2️⃣ Close probation allocations at confirmation date
		today = getdate()
		current_year = today.year

		probation_allocations = frappe.get_all(
			"Leave Allocation",
			filters={
				"employee": self.employee,
				"leave_type": "Privilege Leave for Employees on Probation",
				"from_date": (">=", f"{current_year}-01-01"),
				"to_date": ("<=", f"{current_year}-12-31"),
				"docstatus": 1
			},
			fields=["name", "from_date", "to_date", "creation"],
			order_by="creation desc",
			limit=1
		)
		for alloc in probation_allocations:
			frappe.db.set_value("Leave Allocation", alloc.name, "to_date", confirmation_date)
			frappe.db.set_value("Leave Allocation", alloc.name, "expired", 1)

			probation_ledgers = frappe.get_all(
				"Leave Ledger Entry",
				filters={
					"transaction_name": alloc.name,
					"leave_type": "Privilege Leave for Employees on Probation",
					"employee": self.employee,
					"docstatus": 1
				},
				pluck="name"
			)

			for ledger_name in probation_ledgers:
				frappe.db.set_value("Leave Ledger Entry", ledger_name, "to_date", getdate())
				frappe.db.set_value("Leave Ledger Entry", ledger_name, "is_expired", 1)


		# 3️⃣ Find leave period dynamically
		year = getdate(confirmation_date).year
		from_date = getdate(f"{year}-01-01")
		to_date = getdate(f"{year}-12-31")

		leave_period_name = frappe.db.get_value(
			"Leave Period",
			{"from_date": from_date, "to_date": to_date, "company": company},
			"name"
		)

		if not leave_period_name:
			frappe.throw(f"No Leave Period found for {year} and company {company}")

		leave_period_doc = frappe.get_doc("Leave Period", leave_period_name)

		# 4️⃣ Assign leave policy for confirmed employee
		policy_assign = frappe.new_doc("Leave Policy Assignment")
		policy_assign.employee = emp_doc.name
		policy_assign.leave_policy = "HR-LPOL-2024-00001"
		policy_assign.carry_forward = 1
		policy_assign.assignment_based_on = "Leave Period"
		policy_assign.leave_period = leave_period_doc.name
		policy_assign.effective_from = leave_period_doc.from_date
		policy_assign.effective_to = leave_period_doc.to_date
		policy_assign.save()
		policy_assign.submit()

		# 5️⃣ Create confirmed allocation
		existing = frappe.get_all("Leave Allocation", filters={
			"employee": self.employee,
			"leave_type": "Privilege Leave for Confirmed Employees",
			"from_date": ["<=", leave_period_doc.to_date],
			"to_date": [">=", leave_period_doc.from_date],
			"docstatus": 1
		})

		if not existing:
			alloc = frappe.new_doc("Leave Allocation")
			alloc.employee = self.employee
			alloc.leave_type = "Privilege Leave for Confirmed Employees"
			alloc.from_date = confirmation_date
			alloc.to_date = leave_period_doc.to_date
			alloc.new_leaves_allocated = unused_leaves
			# alloc.unused_leaves = unused_leaves
			alloc.carry_forward = 1
			alloc.leave_policy_assignment = policy_assign.name
			alloc.save()
			alloc.submit()
		else:
			frappe.msgprint(f"Confirmed Leave Allocation already exists: {existing[0].name}")
