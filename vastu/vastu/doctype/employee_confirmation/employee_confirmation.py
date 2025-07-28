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
		
		if date < emp_doc.final_confirmation_date:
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


	# def confirmed_leave_allocate(self):
	# 	emp_doc = frappe.get_doc("Employee",self.employee)
	# 	emp_doc.final_confirmation_date = self.final_confirmation_date
	# 	emp_doc.save(ignore_permissions=True)

	# 	previous_date = emp_doc.final_confirmation_date - timedelta(days=1)

	# 	x = 0
	# 	leave_allocation = frappe.get_all("Leave Allocation", filters= {'employee': self.employee, 'leave_type': 'Privilege Leave for Employees on Probation'},
	# 											order_by='creation desc', limit = 1)
	# 	if leave_allocation:
	# 		for j in leave_allocation:
	# 			leavea_app_docs = frappe.get_doc("Leave Allocation" , j.name)
	# 			x += leavea_app_docs.total_leaves_allocated
	# 			frappe.db.set_value("Leave Allocation", j.name, "to_date", previous_date)

	# 			leave_ledger_entry = frappe.get_all('Leave Ledger Entry', filters={'transaction_name': j.name, 'is_carry_forward': 0})
	# 			for i in leave_ledger_entry:
	# 				leave_ledger_doc = frappe.get_doc("Leave Ledger Entry",i.name)
	# 				leave_ledger_doc.db_set('is_expired',1)


	# 	leave_application = frappe.get_all("Leave Application", filters={'employee':self.employee , 'leave_type': 'Privilege Leave for Employees on Probation','docstatus':1})
	# 	total_leave_days_use = 0
	# 	for i in leave_application:
	# 		leavea_app_doc = frappe.get_doc("Leave Application" , i.name)
	# 		total_leave_days_use += leavea_app_doc.total_leave_days

	# 	leave_used = x - total_leave_days_use

	# 	datetime_str = self.final_confirmation_date.strftime("%Y-%m-%d %H:%M:%S")
	# 	convert_str = datetime_str.split('-')[0]
	# 	end_date = convert_str+'-12-31'

	# 	convert_end_date = datetime.strptime(end_date, "%Y-%m-%d").date()
	# 	minus_date = (convert_end_date - self.final_confirmation_date).days

	# 	next_year = self.final_confirmation_date.year + 1
	# 	day_next_year = date(next_year, 1, 1)
	# 	last_day_next_year = date(next_year, 12, 31)

	# 	leave_period_Doc = frappe.get_doc("Leave Period", "HR-LPR-2024-00003")

	# 	leave_policy_assign = frappe.new_doc("Leave Policy Assignment")	
	# 	leave_policy_assign.employee = emp_doc.name
	# 	leave_policy_assign.leave_policy = 'HR-LPOL-2024-00001'
	# 	leave_policy_assign.carry_forward = 1
	# 	leave_policy_assign.assignment_based_on = 'Leave Period'
	# 	leave_policy_assign.leave_period = leave_period_Doc.name
	# 	leave_policy_assign.effective_from = leave_period_Doc.from_date
	# 	leave_policy_assign.effective_to = leave_period_Doc.to_date
	# 	leave_policy_assign.save()
	# 	leave_policy_assign.submit()


	# 	leave_allocat = frappe.new_doc("Leave Allocation")
	# 	leave_allocat.employee = self.employee
	# 	leave_allocat.leave_type = 'Privilege Leave for Confirmed Employees'
	# 	if leave_used >= minus_date:
	# 		leave_allocat.from_date = day_next_year
	# 		leave_allocat.to_date = last_day_next_year
	# 	else:
	# 		leave_allocat.from_date = self.final_confirmation_date
	# 		leave_allocat.to_date = convert_end_date
	# 	leave_allocat.new_leaves_allocated = leave_used
	# 	leave_allocat.leave_policy_assignment = leave_policy_assign.name
	# 	leave_allocat.carry_forward = 1
	# 	leave_allocat.save()
	# 	leave_allocat.submit()

	# def confirmed_leave_allocate(self):
	# 	from frappe.utils import flt

	# 	emp_doc = frappe.get_doc("Employee", self.employee)
	# 	emp_doc.final_confirmation_date = self.final_confirmation_date
	# 	emp_doc.save(ignore_permissions=True)

	# 	# Step 1: Set old allocation's to_date to 1 day before confirmation
	# 	# previous_date = emp_doc.final_confirmation_date - timedelta(days=1)
	# 	confirmation_date = emp_doc.final_confirmation_date

	# 	# Step 2: Fetch last probation allocation
	# 	x = 0
	# 	leave_allocation = frappe.get_all("Leave Allocation", filters={
	# 		'employee': self.employee,
	# 		'leave_type': 'Privilege Leave for Employees on Probation'
	# 	}, order_by='creation desc', limit=1)

	# 	if leave_allocation:
	# 		for alloc in leave_allocation:
	# 			alloc_doc = frappe.get_doc("Leave Allocation", alloc.name)
	# 			x += flt(alloc_doc.total_leaves_allocated)

	# 			# Cutoff probation leave allocation at confirmation
	# 			# frappe.db.set_value("Leave Allocation", alloc.name, "to_date", previous_date)
	# 			frappe.db.set_value("Leave Allocation", alloc.name, "to_date", confirmation_date)

	# 			# Expire related ledger entries
	# 			ledger_entries = frappe.get_all('Leave Ledger Entry', filters={
	# 				'transaction_name': alloc.name,
	# 				'is_carry_forward': 0
	# 			})
	# 			for entry in ledger_entries:
	# 				frappe.db.set_value("Leave Ledger Entry", entry.name, "is_expired", 1)

	# 	# Step 3: Calculate how many leaves were used under probation
	# 	leave_apps = frappe.get_all("Leave Application", filters={
	# 		'employee': self.employee,
	# 		'leave_type': 'Privilege Leave for Employees on Probation',
	# 		'docstatus': 1
	# 	})

	# 	total_used = 0
	# 	for app in leave_apps:
	# 		app_doc = frappe.get_doc("Leave Application", app.name)
	# 		total_used += flt(app_doc.total_leave_days)

	# 	# Step 4: Calculate unused leaves
	# 	unused_leaves = flt(x - total_used)

	# 	# Step 5: Create new Leave Policy Assignment for Confirmed Employee
	# 	leave_period_doc = frappe.get_doc("Leave Period", "HR-LPR-2024-00003")

	# 	policy_assign = frappe.new_doc("Leave Policy Assignment")
	# 	policy_assign.employee = emp_doc.name
	# 	policy_assign.leave_policy = 'HR-LPOL-2024-00001'
	# 	policy_assign.carry_forward = 1
	# 	policy_assign.assignment_based_on = 'Leave Period'
	# 	policy_assign.leave_period = leave_period_doc.name
	# 	policy_assign.effective_from = leave_period_doc.from_date
	# 	policy_assign.effective_to = leave_period_doc.to_date
	# 	policy_assign.save()
	# 	policy_assign.submit()

	# 	# Step 6: Create new Leave Allocation with unused leaves
	# 	# if not unused_leaves == 0:
	# 	alloc = frappe.new_doc("Leave Allocation")
	# 	alloc.employee = self.employee
	# 	alloc.leave_type = 'Privilege Leave for Confirmed Employees'
	# 	alloc.from_date = leave_period_doc.from_date
	# 	alloc.to_date = leave_period_doc.to_date
	# 	alloc.new_leaves_allocated = unused_leaves
	# 	alloc.carry_forward = 1
	# 	alloc.leave_policy_assignment = policy_assign.name
	# 	alloc.save()
	# 	alloc.submit()


	def confirmed_leave_allocate(self):
		from frappe.utils import flt

		emp_doc = frappe.get_doc("Employee", self.employee)
		emp_doc.final_confirmation_date = self.final_confirmation_date
		emp_doc.save(ignore_permissions=True)

		confirmation_date = emp_doc.final_confirmation_date
		x = 0  # total allocated

		# Step 2: Fetch last probation allocation
		leave_allocation = frappe.get_all("Leave Allocation", filters={
			'employee': self.employee,
			'leave_type': 'Privilege Leave for Employees on Probation'
		}, order_by='creation desc', limit=1)

		if leave_allocation:
			for alloc in leave_allocation:
				alloc_doc = frappe.get_doc("Leave Allocation", alloc.name)
				x += flt(alloc_doc.total_leaves_allocated)

				# Close allocation at confirmation date
				frappe.db.set_value("Leave Allocation", alloc.name, "to_date", confirmation_date)

				# Expire related ledger entries
				ledger_entries = frappe.get_all('Leave Ledger Entry', filters={
					'transaction_name': alloc.name,
					'is_carry_forward': 0
				})
				for entry in ledger_entries:
					frappe.db.set_value("Leave Ledger Entry", entry.name, "is_expired", 1)

		# Step 3: Calculate used leaves during probation
		leave_apps = frappe.get_all("Leave Application", filters={
			'employee': self.employee,
			'leave_type': 'Privilege Leave for Employees on Probation',
			'docstatus': 1
		})

		total_used = 0
		for app in leave_apps:
			app_doc = frappe.get_doc("Leave Application", app.name)
			total_used += flt(app_doc.total_leave_days)

		unused_leaves = flt(x - total_used)

		# # 🔍 Debug log
		# print(f"Total Allocated (Probation): {x}")
		# print(f"Total Used: {total_used}")
		# print(f"Unused to Carry Forward: {unused_leaves}")

		# frappe.msgprint(f"Allocated: {x} | Used: {total_used} | Unused: {unused_leaves}")

		# Step 5: Assign Leave Policy for Confirmed Employee
		leave_period_doc = frappe.get_doc("Leave Period", "HR-LPR-2024-00003")

		policy_assign = frappe.new_doc("Leave Policy Assignment")
		policy_assign.employee = emp_doc.name
		policy_assign.leave_policy = 'HR-LPOL-2024-00001'
		policy_assign.carry_forward = 1
		policy_assign.assignment_based_on = 'Leave Period'
		policy_assign.leave_period = leave_period_doc.name
		policy_assign.effective_from = leave_period_doc.from_date
		policy_assign.effective_to = leave_period_doc.to_date
		policy_assign.save()
		policy_assign.submit()

		existing = frappe.get_all("Leave Allocation", filters={
			"employee": self.employee,
			"leave_type": 'Privilege Leave for Confirmed Employees',
			"from_date": ["<=", leave_period_doc.to_date],
			"to_date": [">=", leave_period_doc.from_date],
			"docstatus": 1
		})

		if not existing:
			alloc = frappe.new_doc("Leave Allocation")
			alloc.employee = self.employee
			alloc.leave_type = 'Privilege Leave for Confirmed Employees'
			alloc.from_date = leave_period_doc.from_date
			alloc.to_date = leave_period_doc.to_date
			alloc.new_leaves_allocated = unused_leaves
			alloc.carry_forward = 1
			alloc.leave_policy_assignment = policy_assign.name
			alloc.save()
			alloc.submit()
		else:
			frappe.msgprint(f"Confirmed Leave Allocation already exists: {existing[0].name}")