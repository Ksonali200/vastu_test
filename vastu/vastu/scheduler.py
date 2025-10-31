from warnings import filters
import frappe
from frappe import _
from frappe.utils.background_jobs import enqueue
from datetime import *
import calendar
from frappe.utils.data import today
from hrms.hr.doctype.shift_type.shift_type import *
import pytz
from pytz import timezone
import calendar
from datetime import datetime,timedelta
import json
import logging
from frappe.core.doctype.user.user import *
from hrms.hr.doctype.leave_application.leave_application import get_leave_details
from datetime import date
from calendar import monthrange


def update_pip_state():
	print("PSP")
	records = frappe.get_all(
		"Employee Performance Improvement Plan",
		filters={"pip_state": ["in", ["PIP 1", "PIP 2"]]},
		fields=["name", "pip_state"]
	)

	for rec in records:
		old_state = rec.pip_state
		new_state = None

		if old_state == "PIP 1":
			new_state = "PSP1"
		elif old_state == "PIP 2":
			new_state = "PSP2"

		if new_state:
			frappe.db.set_value("Employee Performance Improvement Plan", rec.name, "pip_state", new_state)
			print(f"Updated {rec.name}: {old_state} → {new_state}")

	frappe.db.commit()
	print("✅ All applicable records updated successfully.")

 
	
@frappe.whitelist()
def get_vastu_settings():
	vastu_settings = frappe.get_doc("Vastu Settings","Vastu Settings")
	if vastu_settings:
		return vastu_settings
	else:
		return False

	
@frappe.whitelist()
def employee_confirmation_daily_reminder():

	emp_get_all = frappe.get_all("Employee" , filters={'status':'Active','confirmation_status':['in',['On Probation', 'Probation extended']]})
	no = 1
	for i in emp_get_all:
		no += 1
		emp_get_doc = frappe.get_doc("Employee", i.name)
		confimed_date =  emp_get_doc.final_confirmation_date
		today_date = today()
		xx = datetime.strptime(today_date,"%Y-%m-%d").date()

		y = (confimed_date -xx).days
		if y >= 0 and y <= 30:
			send_pre_incubation_offer_email(emp_get_doc , y)


@frappe.whitelist()
def send_pre_incubation_offer_email(emp_get_doc , y):
	try:
		email_doc = frappe.get_doc("Email Account","Notifications")
		if email_doc:
			email_args = {
				"recipients": emp_get_doc.l1_manager,
				# "cc" : [doc.l2_manager,doc.hr_manager],
				"sender": email_doc.email_id,
				"subject": "Notification: Completion of Probation Period of {0}".format(emp_get_doc.get("employee_name")),
				"message": frappe.render_template("templates/email/employee_confirmation_daily_reminder.html", {"doc": emp_get_doc, "datediff" : y}),
				"now": True,
			}
		frappe.enqueue(method=frappe.sendmail, queue='short', timeout=300, is_async=True, delayed=False, **email_args)
	except Exception as e:
		frappe.log_error(e)



@frappe.whitelist()
def allocate_wellness_leaves():
	#allocate leaves only to female employees
	get_female_emp = frappe.db.sql("""SELECT name from `tabEmployee` where status in ('Active', 'Resigned') and gender = 'Female' """,as_dict=1)
	get_female_emp_list = [item.name for item in get_female_emp]
	todays_date = date.today() 
	res = calendar.monthrange(todays_date.year, todays_date.month)[1]
	for row in get_female_emp:
		check_leave_allocation = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Wellness Leave','docstatus':1, 'to_date':['!=',datetime(todays_date.year, todays_date.month, res).date()]}, 'name')
		if check_leave_allocation:
			get_doc = frappe.get_doc('Leave Allocation', check_leave_allocation)
			frappe.db.set_value('Leave Allocation', {'name':check_leave_allocation}, 'docstatus', 2)
			frappe.db.commit()
			#frappe.msgprint('Leaves are allocated to this employee:{0}'.format(row.get('name')))
			check_leave_allocation1 = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Wellness Leave','docstatus':1, 'to_date':datetime(todays_date.year, todays_date.month, res).date()}, 'name')
			if check_leave_allocation1:
				pass
			else:
				get_leaves = frappe.db.get_value('Leave Type',{'leave_type_name':'Wellness Leave'}, 'max_leaves_allowed')
				leave_allocation = frappe.new_doc('Leave Allocation')
				leave_allocation.employee = row.get('name')
				leave_allocation.from_date = datetime(todays_date.year, todays_date.month,1).date()
				leave_allocation.to_date = datetime(todays_date.year, todays_date.month, res).date()
				leave_allocation.leave_type = 'Wellness Leave'
				leave_allocation.new_leaves_allocated = get_leaves
				leave_allocation.save()
				leave_allocation.submit()
				frappe.msgprint('Leaves are allocated to this employee.')
		else:
			check_leave_allocation1 = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Wellness Leave','docstatus':1, 'to_date':datetime(todays_date.year, todays_date.month, res).date()}, 'name')
			if check_leave_allocation1:
				pass
			else:
				get_leaves = frappe.db.get_value('Leave Type',{'leave_type_name':'Wellness Leave'}, 'max_leaves_allowed')
				leave_allocation = frappe.new_doc('Leave Allocation')
				leave_allocation.employee = row.get('name')
				leave_allocation.from_date = datetime(todays_date.year, todays_date.month, 1).date()
				leave_allocation.to_date = datetime(todays_date.year, todays_date.month, res).date()
				leave_allocation.leave_type = 'Wellness Leave'
				leave_allocation.new_leaves_allocated = get_leaves
				leave_allocation.save()
				leave_allocation.submit()
				frappe.msgprint('Leaves are allocated to this employee.')



@frappe.whitelist()
def allocate_maternity_leave():
	get_leave_allocation = frappe.db.sql("""SELECT employee from `tabLeave Allocation` where leave_type in ('Maternity Leave', 'Maternity Leave for 3rd Child') """, as_dict=1)

	get_leave_allocation_list = [item.employee for item in get_leave_allocation]

	if len(get_leave_allocation_list) > 1:
		get_female_emp = frappe.db.sql("""SELECT name, custom_number_of_children from `tabEmployee` where status in ('Active','Resigned') and gender = 'Female' and marital_status = 'Married' and name not in {0} """.format(tuple(get_leave_allocation_list)),as_dict=1)
		get_female_emp_list = [item.name for item in get_female_emp]
		todays_date = date.today() 

		for row in get_female_emp:
			check_leave_allocation = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Maternity Leave','docstatus':1}, 'name')
			check_leave_allocation1 = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Maternity Leave for 3rd Child','docstatus':1}, 'name')
			if check_leave_allocation != None or check_leave_allocation1 != None:
				pass
			else:
				if row.get('custom_number_of_children') == '0' or row.get('custom_number_of_children') == '1':
					get_leaves = frappe.db.get_value('Leave Type',{'leave_type_name':'Maternity Leave'}, 'max_leaves_allowed')
					leave_allocation = frappe.new_doc('Leave Allocation')
					leave_allocation.employee = row.get('name')
					leave_allocation.from_date = todays_date
					leave_allocation.to_date = datetime(2099, 12, 31).date()
					leave_allocation.leave_type = 'Maternity Leave'
					leave_allocation.new_leaves_allocated = get_leaves
					leave_allocation.save()
					leave_allocation.submit()
					frappe.msgprint('Leaves are allocated to this employee.')
				elif row.get('custom_number_of_children') == '2':
					get_leaves = frappe.db.get_value('Leave Type',{'leave_type_name':'Maternity Leave for 3rd Child'}, 'max_leaves_allowed')
					leave_allocation = frappe.new_doc('Leave Allocation')
					leave_allocation.employee = row.get('name')
					leave_allocation.from_date = todays_date
					leave_allocation.to_date = datetime(2099, 12, 31).date()
					leave_allocation.leave_type = 'Maternity Leave for 3rd Child'
					leave_allocation.new_leaves_allocated = get_leaves
					leave_allocation.save()
					leave_allocation.submit()
					frappe.msgprint('Leaves are allocated to this employee.')
				else:
					pass
	elif len(get_leave_allocation_list) == 1:
		get_female_emp = frappe.db.sql("""SELECT name, custom_number_of_children from `tabEmployee` where status in ('Active','Resigned') and gender = 'Female' and marital_status = 'Married' and name != {0} """.format(get_leave_allocation_list[0]),as_dict=1)
		get_female_emp_list = [item.name for item in get_female_emp]
		


		todays_date = date.today() 

		for row in get_female_emp:
			check_leave_allocation = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Maternity Leave','docstatus':1}, 'name')
			check_leave_allocation1 = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Maternity Leave for 3rd Child','docstatus':1}, 'name')
			if check_leave_allocation != None or check_leave_allocation1 != None:
				pass
			else:
				if row.get('custom_number_of_children') == '0' or row.get('custom_number_of_children') == '1':
					get_leaves = frappe.db.get_value('Leave Type',{'leave_type_name':'Maternity Leave'}, 'max_leaves_allowed')
					leave_allocation = frappe.new_doc('Leave Allocation')
					leave_allocation.employee = row.get('name')
					leave_allocation.from_date = todays_date
					leave_allocation.to_date = datetime(2099, 12, 31).date()
					leave_allocation.leave_type = 'Maternity Leave'
					leave_allocation.new_leaves_allocated = get_leaves
					leave_allocation.save()
					leave_allocation.submit()
					frappe.msgprint('Leaves are allocated to this employee.')
				elif row.get('custom_number_of_children') == '2':
					get_leaves = frappe.db.get_value('Leave Type',{'leave_type_name':'Maternity Leave for 3rd Child'}, 'max_leaves_allowed')
					leave_allocation = frappe.new_doc('Leave Allocation')
					leave_allocation.employee = row.get('name')
					leave_allocation.from_date = todays_date
					leave_allocation.to_date = datetime(2099, 12, 31).date()
					leave_allocation.leave_type = 'Maternity Leave for 3rd Child'
					leave_allocation.new_leaves_allocated = get_leaves
					leave_allocation.save()
					leave_allocation.submit()
					frappe.msgprint('Leaves are allocated to this employee.')
				else:
					pass
	else:
		get_female_emp = frappe.db.sql("""SELECT name, custom_number_of_children from `tabEmployee` where status in ('Active','Resigned') and gender = 'Female' and marital_status = 'Married' """,as_dict=1)
		
		get_female_emp_list = [item.name for item in get_female_emp]
		
		todays_date = date.today() 


		for row in get_female_emp:
			check_leave_allocation = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Maternity Leave','docstatus':1}, 'name')
			check_leave_allocation1 = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Maternity Leave for 3rd Child','docstatus':1}, 'name')
			if check_leave_allocation != None or check_leave_allocation1 != None:
				pass
			else:
				if row.get('custom_number_of_children') == '0' or row.get('custom_number_of_children') == '1':
					get_leaves = frappe.db.get_value('Leave Type',{'leave_type_name':'Maternity Leave'}, 'max_leaves_allowed')
					leave_allocation = frappe.new_doc('Leave Allocation')
					leave_allocation.employee = row.get('name')
					leave_allocation.from_date = todays_date
					leave_allocation.to_date = datetime(2099, 12, 31).date()
					leave_allocation.leave_type = 'Maternity Leave'
					leave_allocation.new_leaves_allocated = get_leaves
					leave_allocation.save()
					leave_allocation.submit()
					frappe.msgprint('Leaves are allocated to this employee.')
				elif row.get('custom_number_of_children') == '2':
					get_leaves = frappe.db.get_value('Leave Type',{'leave_type_name':'Maternity Leave for 3rd Child'}, 'max_leaves_allowed')
					leave_allocation = frappe.new_doc('Leave Allocation')
					leave_allocation.employee = row.get('name')
					leave_allocation.from_date = todays_date
					leave_allocation.to_date = datetime(2099, 12, 31).date()
					leave_allocation.leave_type = 'Maternity Leave for 3rd Child'
					leave_allocation.new_leaves_allocated = get_leaves
					leave_allocation.save()
					leave_allocation.submit()
					frappe.msgprint('Leaves are allocated to this employee.')
				elif row.get('custom_number_of_children') == None:
					get_leaves = frappe.db.get_value('Leave Type',{'leave_type_name':'Maternity Leave'}, 'max_leaves_allowed')
					leave_allocation = frappe.new_doc('Leave Allocation')
					leave_allocation.employee = row.get('name')
					leave_allocation.from_date = todays_date
					leave_allocation.to_date = datetime(2099, 12, 31).date()
					leave_allocation.leave_type = 'Maternity Leave'
					leave_allocation.new_leaves_allocated = get_leaves
					leave_allocation.save()
					leave_allocation.submit()
				else:
					get_leaves = frappe.db.get_value('Leave Type',{'leave_type_name':'Maternity Leave'}, 'max_leaves_allowed')
					leave_allocation = frappe.new_doc('Leave Allocation')
					leave_allocation.employee = row.get('name')
					leave_allocation.from_date = todays_date
					leave_allocation.to_date = datetime(2099, 12, 31).date()
					leave_allocation.leave_type = 'Maternity Leave'
					leave_allocation.new_leaves_allocated = get_leaves
					leave_allocation.save()
					leave_allocation.submit()



@frappe.whitelist()
def allocate_paternity_leave():
	get_leave_allocation = frappe.db.sql("""SELECT employee, employee_name from `tabLeave Allocation` where docstatus =1 and leave_type = 'Paternity Leave' """, as_dict=1)

	get_leave_allocation_list = [item.employee for item in get_leave_allocation]


	if len(get_leave_allocation_list) > 1:
		get_male_emp = frappe.db.sql("""SELECT name from `tabEmployee` where gender = 'Male' and marital_status = 'Married' and status in ('Active', 'Resigned') and name not in {0} limit 200 """.format(tuple(get_leave_allocation_list)),as_dict=1)
		todays_date = date.today()

		for row in get_male_emp:
			check_leave_allocation = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Paternity Leave','docstatus':1}, 'name')
			if check_leave_allocation:
				pass
			else:
				get_leaves = frappe.db.get_value('Leave Type',{'leave_type_name':'Paternity Leave'}, 'max_leaves_allowed')
				leave_allocation = frappe.new_doc('Leave Allocation')
				leave_allocation.employee = row.get('name')
				leave_allocation.from_date = todays_date
				leave_allocation.to_date = datetime(2099, 12, 31).date()
				leave_allocation.leave_type = 'Paternity Leave'
				leave_allocation.new_leaves_allocated = get_leaves
				leave_allocation.save()
				leave_allocation.submit()
	elif len(get_leave_allocation_list) == 1:
		get_male_emp = frappe.db.sql("""SELECT name from `tabEmployee` where gender = 'Male' and marital_status = 'Married' and status in ('Active', 'Resigned') and name != '{0}' limit 200 """.format(get_leave_allocation_list[0]),as_dict=1)
		todays_date = date.today()

		for row in get_male_emp:
			check_leave_allocation = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Paternity Leave','docstatus':1}, 'name')
			if check_leave_allocation:
				pass
			else:
				get_leaves = frappe.db.get_value('Leave Type',{'leave_type_name':'Paternity Leave'}, 'max_leaves_allowed')
				leave_allocation = frappe.new_doc('Leave Allocation')
				leave_allocation.employee = row.get('name')
				leave_allocation.from_date = todays_date
				leave_allocation.to_date = datetime(2099, 12, 31).date()
				leave_allocation.leave_type = 'Paternity Leave'
				leave_allocation.new_leaves_allocated = get_leaves
				leave_allocation.save()
				leave_allocation.submit()
	else:
		pass



@frappe.whitelist()
def allocate_privilege_leave():
	#allocate privilege leave to the employees who became permanent today
	get_emp = frappe.db.sql("""SELECT name from `tabEmployee` where status = 'Active' and confirmation_status = 'Confirmed' """, as_dict=1)
	todays_date = date.today()
	for row in get_emp:
		check_leave_allocation = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Privilege Leave for Confirmed Employees','docstatus':1}, 'name')
		if check_leave_allocation:
			pass
		else:
			get_leaves = frappe.db.get_value('Leave Type',{'leave_type_name':'Privilege Leave for Confirmed Employees'}, 'max_leaves_allowed')
			leave_allocation = frappe.new_doc('Leave Allocation')
			leave_allocation.employee = row.get('name')
			leave_allocation.from_date = todays_date
			leave_allocation.to_date = datetime(todays_date.year, 12, 31).date()
			leave_allocation.leave_type = 'Privilege Leave for Confirmed Employees'
			leave_allocation.new_leaves_allocated = get_leaves
			leave_allocation.save()
			leave_allocation.submit()





@frappe.whitelist()
def scheduler_for_normal_shift():
	get_timezone = frappe.db.get_single_value('System Settings', 'time_zone') or 'Asia/Kolkata'
	todays_datetime = datetime.now(timezone(get_timezone)).strftime('%Y-%m-%d %H:%M:%S')
	doc = frappe.get_doc('Shift Type',{'name':'Normal'})
	doc.last_sync_of_checkin = todays_datetime
	doc.save(ignore_permissions=True)
	frappe.db.set_value('Shift Type',{'name':'Normal'}, 'last_sync_of_checkin',todays_datetime)
	frappe.db.commit()
	doc.process_auto_attendance()
	doc.reload()
    



@frappe.whitelist()
def schedular_of_retired_employees():
	todays_datetime = datetime.now()
	
	get_emp = frappe.db.sql("""SELECT name, employee_name, date_of_birth from `tabEmployee` """, as_dict =1)
	

	get_days = frappe.get_doc('Vastu Settings')



	hr_user = frappe.db.sql("""SELECT parent from `tabHas Role` where role in ('HR User','HR Manager') and parenttype = 'User' """, as_dict =1)
	hr_user_list = [item.parent for item in hr_user]

	for row in get_emp:
		if get_days.retirement_notification_in_days != None:
			end_date = row.get('date_of_birth') + timedelta(get_days.retirement_notification_in_days)
		else:
			end_date = row.get('date_of_birth') + timedelta(60)
		
		start_date = todays_datetime.date()
		difference  = start_date - end_date
		difference_in_years = int((difference.days + difference.seconds/86400)/365.2425)

		main_hr_user = frappe.db.get_value('Employee', {'name':row.get('name')}, 'hr_manager')

		# subject = 'Employee Retirement Notification'

		# message = 'Employee:{0} is going to retire in next month on this date:{1}'.format(row.get('employee_name'), (start_date + timedelta(get_days.retirement_notification_in_days - 30)))

		if difference_in_years == 60:
			if main_hr_user:
				print('there is an employee of 60')
				#frappe.sendmail(recipients = main_hr_user ,sender = None,subject = subject,message =message)
			else:
				pass
				#frappe.msgprint('HR Manager is not assigned to employee:{0}'.row.get('name'))



@frappe.whitelist()
def sending_notification_of_employee_survey():
	#this method sends notification to submit the form of employee survey to the new joinee.
	todays_datetime = datetime.now()
	prev_month = int(todays_datetime.month) - 1
	get_emp = frappe.db.sql("""SELECT name,company_email, employee_name from `tabEmployee` where month(date_of_joining) = {0}""".format(prev_month), as_dict=1)

	for row in get_emp:
		subject = 'Employee survey notification'

		message = '''<p>Please fill up the employee survey form.</p>'''

		frappe.sendmail(recipients = row.get('company_email') ,sender = None,subject = subject,message =message)




@frappe.whitelist()
def calculate_age_of_employee():
	batch_size = 200
	todays_date = datetime.now()
	todays_datetime = datetime.now()
	
	month = todays_datetime.month
	
	year = todays_datetime.year
	
	day = todays_datetime.day

	get_emp_data = frappe.db.sql("""SELECT name, date_of_birth,year(date_of_birth) as year, month(date_of_birth) as month, day(date_of_birth) as day from `tabEmployee` where status = 'Active' or status = 'Resigned' order by modified desc """, as_dict=1)
	total_employees = len(get_emp_data)
	batches = (total_employees + batch_size - 1) // batch_size
	for batch in range(batches):
		batch_start = batch * batch_size
		batch_end = batch_start + batch_size
		emp = get_emp_data[batch_start:batch_end]
		frappe.enqueue(method="vastu.vastu.scheduler.calculate_age_of_employee_in_batches",get_emp_data=emp,queue='long',timeout=6000)



@frappe.whitelist()
def calculate_age_of_employee_in_batches(get_emp_data):
	todays_datetime = datetime.now()
	month = todays_datetime.month
	year = todays_datetime.year
	day = todays_datetime.day
	for row in get_emp_data:
		if row.get('month') == int(month):
			if row.get('day') == int(day):
				start_date = todays_datetime.date()
				difference  = start_date - row.get('date_of_birth')
				difference_in_years = int((difference.days + difference.seconds/86400)/365.2425)
				try:
					frappe.db.set_value("Employee",row['name'], "age", difference_in_years)
				except Exception as e:
					frappe.error_log(e)
			else:
				pass
		else:
			start_date = todays_datetime.date()
			difference  = start_date - row.get('date_of_birth')
			difference_in_years = int((difference.days + difference.seconds/86400)/365.2425)
			try:
				frappe.db.set_value("Employee",row['name'], "age", difference_in_years)
			except Exception as e:
				frappe.error_log(e)



@frappe.whitelist()
def employee_attachments():
	employee_attachments = frappe.db.sql("""SELECT eq.name,r.recipient, eq.attachments from `tabEmail Queue` eq join `tabEmail Queue Recipient` r on eq.name = r.parent LIMIT 100""", as_dict=1)
	for row in employee_attachments:
		for i in row.get('attachments'):
			pass



@frappe.whitelist()
def employee_leave_policy_assignment():
	vastu_settings = frappe.get_doc('Vastu Settings')
	
	current_leave_period = vastu_settings.current_leave_period
	
	to_date = frappe.get_value('Leave Period', {'name':current_leave_period}, 'to_date')

	from_date = frappe.get_value('Leave Period', {'name':current_leave_period}, 'from_date')
	
	todays_date = date.today()
	get_emp = frappe.db.sql("""SELECT name,date_of_joining, employee_name, confirmation_status from `tabEmployee` where status = 'Active' """, as_dict=1)
	count = 0
	for row in get_emp:
		if row.get('confirmation_status') == None:
			pass
		elif row.get('confirmation_status') == 'Confirmed':
			employee_confirmation_date = frappe.get_value('Employee', {'name':row.get('name')}, 'final_confirmation_date')

			if employee_confirmation_date.year == to_date.year:
				if employee_confirmation_date == to_date:
					check_leave_allocation = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Privilege Leave for Confirmed Employees','docstatus':1}, 'name')

					check_leave_policy = frappe.db.get_value('Leave Policy Assignment', {'employee':row.get('name'), 'leave_policy':vastu_settings.leave_policy_for_confirmed_employees,'docstatus':1}, 'name')

					if check_leave_policy:
						pass
					else:
						if check_leave_allocation:
							pass
						else:
							assign_leave_policy = frappe.new_doc('Leave Policy Assignment')
							assign_leave_policy.employee = row.get('name')
							assign_leave_policy.employee_name = row.get('employee_name')
							assign_leave_policy.assignment_based_on = None
							assign_leave_policy.effective_from = employee_confirmation_date
							assign_leave_policy.effective_to = to_date
							assign_leave_policy.leave_period = vastu_settings.current_leave_period
							assign_leave_policy.leave_policy = vastu_settings.leave_policy_for_confirmed_employees
							assign_leave_policy.carry_forward = 1
							assign_leave_policy.save(ignore_permissions= True)
							assign_leave_policy.submit()
							frappe.db.commit()
				else:
					check_leave_allocation = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Privilege Leave for Confirmed Employees','docstatus':1}, 'name')

					check_leave_policy = frappe.db.get_value('Leave Policy Assignment', {'employee':row.get('name'), 'leave_policy':vastu_settings.leave_policy_for_confirmed_employees,'docstatus':1}, 'name')

					if check_leave_policy:
						pass
					else:
						if check_leave_allocation:
							pass
						else:
							assign_leave_policy = frappe.new_doc('Leave Policy Assignment')
							assign_leave_policy.employee = row.get('name')
							assign_leave_policy.employee_name = row.get('employee_name')
							assign_leave_policy.assignment_based_on = None
							assign_leave_policy.effective_from = employee_confirmation_date
							assign_leave_policy.effective_to = to_date
							assign_leave_policy.leave_period = vastu_settings.current_leave_period
							assign_leave_policy.leave_policy = vastu_settings.leave_policy_for_confirmed_employees
							assign_leave_policy.carry_forward = 1
							assign_leave_policy.save(ignore_permissions= True)
							assign_leave_policy.submit()
							frappe.db.commit()
			elif int(employee_confirmation_date.year) - 1 == int(to_date.year):
				check_leave_allocation = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Privilege Leave for Employees on Probation','docstatus':1}, 'name')

				check_leave_policy = frappe.db.get_value('Leave Policy Assignment', {'employee':row.get('name'), 'leave_policy':vastu_settings.leave_policy_for_employees_on_probation,'docstatus':1, 'effective_to':employee_confirmation_date}, 'name')

				if check_leave_policy:
					pass
				else:
					if check_leave_allocation:
						pass
					else:
						assign_leave_policy = frappe.new_doc('Leave Policy Assignment')
						assign_leave_policy.employee = row.get('name')
						assign_leave_policy.employee_name = row.get('employee_name')
						assign_leave_policy.assignment_based_on = None
						assign_leave_policy.effective_from = todays_date
						assign_leave_policy.effective_to = to_date
						assign_leave_policy.leave_policy = vastu_settings.leave_policy_for_employees_on_probation
						assign_leave_policy.carry_forward = 1
						assign_leave_policy.save(ignore_permissions= True)
						assign_leave_policy.submit()
						frappe.db.commit()
			else:
				check_leave_allocation = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Privilege Leave for Confirmed Employees','docstatus':1}, 'name')

				check_leave_policy = frappe.db.get_value('Leave Policy Assignment', {'employee':row.get('name'), 'leave_policy':vastu_settings.leave_policy_for_confirmed_employees,'docstatus':1}, 'name')

				if check_leave_policy:
					pass
				else:
					if check_leave_allocation:
						pass
					else:
						assign_leave_policy = frappe.new_doc('Leave Policy Assignment')
						assign_leave_policy.employee = row.get('name')
						assign_leave_policy.employee_name = row.get('employee_name')
						assign_leave_policy.assignment_based_on = None
						assign_leave_policy.effective_from = from_date
						assign_leave_policy.effective_to = to_date
						assign_leave_policy.leave_period = vastu_settings.current_leave_period
						assign_leave_policy.leave_policy = vastu_settings.leave_policy_for_confirmed_employees
						assign_leave_policy.carry_forward = 1
						assign_leave_policy.save(ignore_permissions= True)
						assign_leave_policy.submit()
						frappe.db.commit()
		elif row.get('confirmation_status') == 'On Probation' or row.get('confirmation_status') == 'Probation extended':
			
			employee_confirmation_date = frappe.get_value('Employee', {'name':row.get('name')}, 'final_confirmation_date')
			
			if employee_confirmation_date.year == to_date.year:
				check_leave_allocation = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Privilege Leave for Employees on Probation','docstatus':1}, 'name')

				check_leave_policy = frappe.db.get_value('Leave Policy Assignment', {'employee':row.get('name'), 'leave_policy':vastu_settings.leave_policy_for_employees_on_probation,'docstatus':1, 'effective_to':employee_confirmation_date}, 'name')

				if check_leave_policy:
					pass
				else:
					if check_leave_allocation:
						pass
					else:
						todays_date = date.today()
						assign_leave_policy = frappe.new_doc('Leave Policy Assignment')
						assign_leave_policy.employee = row.get('name')
						assign_leave_policy.employee_name = row.get('employee_name')
						assign_leave_policy.assignment_based_on = None
						assign_leave_policy.effective_from = from_date
						assign_leave_policy.effective_to = employee_confirmation_date
						assign_leave_policy.leave_policy = vastu_settings.leave_policy_for_employees_on_probation
						assign_leave_policy.carry_forward = 1
						assign_leave_policy.save(ignore_permissions= True)
						assign_leave_policy.submit()
						frappe.db.commit()
			elif abs(int(to_date.year) - int(employee_confirmation_date.year)) == 1:
				check_leave_allocation = frappe.db.get_value('Leave Allocation', {'employee':row.get('name'), 'leave_type':'Privilege Leave for Employees on Probation','docstatus':1}, 'name')

				check_leave_policy = frappe.db.get_value('Leave Policy Assignment', {'employee':row.get('name'), 'leave_policy':vastu_settings.leave_policy_for_employees_on_probation,'docstatus':1, 'effective_to':to_date}, 'name')

				if check_leave_policy:
					pass
				else:
					if check_leave_allocation:
						pass
					else:
						todays_date = date.today()
						assign_leave_policy = frappe.new_doc('Leave Policy Assignment')
						assign_leave_policy.employee = row.get('name')
						assign_leave_policy.employee_name = row.get('employee_name')
						assign_leave_policy.assignment_based_on = 'Joining Date'
						assign_leave_policy.effective_to = to_date
						assign_leave_policy.leave_policy = vastu_settings.leave_policy_for_employees_on_probation
						assign_leave_policy.carry_forward = 1
						assign_leave_policy.save(ignore_permissions= True)
						assign_leave_policy.submit()
						frappe.db.commit()
			elif int(to_date.year) - int(employee_confirmation_date.year) > 1:
				pass
			else:
				pass
		else:
			pass




@frappe.whitelist()
def generate_backdated_attendance_in_batches():
	batch_size = 200
	todays_date = datetime.now()
	end_date = todays_date - timedelta(3)
	get_emp_checkin = frappe.db.sql("""SELECT employee, employee_name,time , name from `tabEmployee Checkin` where time >= '{0}' and log_type = 'IN' order by time desc """.format(end_date.date(), todays_date.date()),as_dict =1)
	total_employees = len(get_emp_checkin)
	batches = (total_employees + batch_size - 1) // batch_size
	for batch in range(batches):
		batch_start = batch * batch_size
		batch_end = batch_start + batch_size
		emp = get_emp_checkin[batch_start:batch_end]
		frappe.enqueue(method="vastu.vastu.scheduler.employee_backdated_attendance",employees=emp,queue='long',timeout=12000)


@frappe.whitelist()
def employee_backdated_attendance(employees=None):
	for row in employees:
		date1 = (row.get('time')).date()
		get_attendance = frappe.db.sql("""SELECT name, employee, employee_name, status from `tabAttendance` where date(attendance_date) = '{0}' and employee = '{1}' """.format(date1, row.get('employee')), as_list=1)
		if get_attendance:
			if get_attendance[0][3] == 'Absent':
				frappe.db.set_value('Attendance', {'name':get_attendance[0][0]}, 'status', 'Present')
				frappe.db.set_value('Employee Checkin', {'name': row.get('name')},'skip_auto_attendance',1)
				frappe.db.set_value('Employee Checkin', {'name': row.get('name')},'attendance',get_attendance[0][0])
				frappe.db.commit()
			elif get_attendance[0][3] == 'Present':
				frappe.db.set_value('Employee Checkin', {'name': row.get('name')},'skip_auto_attendance',1)
				frappe.db.set_value('Employee Checkin', {'name': row.get('name')},'attendance',get_attendance[0][0])
				frappe.db.commit()
			elif get_attendance[0][3] == 'On Leave':
				pass
			elif get_attendance[0][3] == 'Work from Home':
				pass
		else:
			get_company = frappe.get_value('Employee', {'name':row.get('employee')}, 'company')
			get_emp_status = frappe.get_value('Employee', {'name':row.get('employee')}, 'status')
			if get_emp_status != 'Inactive':
				get_shift = frappe.get_value('Employee', {'name':row.get('employee')}, 'default_shift')
				attendance = frappe.new_doc('Attendance')
				attendance.employee = row.get('employee')
				attendance.attendance_date = str(date1)
				attendance.status = 'Present'
				attendance.company = get_company
				if get_shift:
					attendance.shift = get_shift
				attendance.save(ignore_permissions=True)
				attendance.submit()
				frappe.db.set_value('Employee Checkin', {'name': row.get('name')},'skip_auto_attendance',1)
				frappe.db.set_value('Employee Checkin', {'name': row.get('name')},'attendance',attendance.name)
				frappe.db.commit()



@frappe.whitelist(allow_guest=True)
def custom_generate_keys_scheduler():
	get_users = frappe.db.sql("""SELECT name from `tabUser` where api_key is NULL and api_secret is NULL limit 100""", as_dict=1)
	
	get_user_list = [item.name for item in get_users]

	try:
		if get_users:
			for i in get_user_list:
				get_api_secret = generate_keys(i)
	except Exception as e:
		frappe.log_error("Error while create stock inward", e)


#vastu.vastu.scheduler.get_employee_updates

@frappe.whitelist(allow_guest=True)
def get_employee_updates():
	get_emp = frappe.db.sql("""SELECT data, docname from `tabVersion` where ref_doctype = 'Employee' and creation > (now() - interval 120 minute)""", as_dict=1)

	get_emp_fields = frappe.db.sql("""desc `tabEmployee`""", as_list=1)

	get_emp_fields_list = ['name', 'creation', 'modified', 'modified_by', 'owner', 'docstatus', 'idx', 'employee', 'naming_series', 'first_name', 'middle_name', 'last_name', 'employee_name', 'gender', 'date_of_birth', 'salutation', 'date_of_joining', 'image', 'status', 'user_id', 'create_user_permission', 'company', 'department', 'employee_number', 'designation', 'reports_to', 'branch', 'scheduled_confirmation_date', 'final_confirmation_date', 'contract_end_date', 'notice_number_of_days', 'date_of_retirement', 'cell_number', 'personal_email', 'company_email', 'prefered_contact_email', 'prefered_email', 'unsubscribed', 'current_address', 'current_accommodation_type', 'permanent_address', 'permanent_accommodation_type', 'person_to_be_contacted', 'emergency_phone_number', 'relation', 'attendance_device_id', 'holiday_list', 'ctc', 'salary_currency', 'salary_mode', 'bank_name', 'bank_ac_no', 'iban', 'marital_status', 'family_background', 'blood_group', 'health_details', 'passport_number', 'valid_upto', 'date_of_issue', 'place_of_issue', 'bio', 'resignation_letter_date', 'relieving_date', 'held_on', 'new_workplace', 'leave_encashed', 'encashment_date', 'reason_for_leaving', 'feedback', 'lft', 'rgt', 'old_parent', '_user_tags', '_comments', '_assign', '_liked_by', 'employment_type', 'grade', 'job_applicant', 'default_shift', 'expense_approver', 'leave_approver', 'shift_request_approver', 'payroll_cost_center', 'health_insurance_provider', 'health_insurance_no', 'pan_number', 'provident_fund_account', 'ifsc_code', 'micr_code', 'custom_sign', 'name_as_per_aadhar', 'fathers_name', 'age', 'abbreviates', 'parent_designation', 'l2_manager', 'hr_manager', 'business_vertical', 'function', 'sub_function', 'branch_name', 'branch_cost_center', 'city', 'area', 'state_bifurcation', 'state', 'zone', 'spoke', 'confirmation_status', 'esic_applicable', 'esi_number', 'lwf_applicable', 'nps_account_number', 'aadhar_number', 'pf_applicable', 'uan_number', 'pf_grosslimit', 'food_card_number', 'marriage_date', 'photo_uploaded', 'is_disabled', 'type_of_disability', 'reports_to_name', 'l2_manager_name', 'hr_manager_name', 'l1_manager', 'previous_l2_manager', 'previous_hr_manager', 'exit_manager', 'exit_manager_name', 'custom_pip_status', 'sent_confirmation', 'pip_status', 'custom_employee_pre_joning', 'entity_date_of_joining', 'sub_department', 'custom_mother_tongue', 'custom_cibil_report', 'custom_medical_fitness_certificate', 'custom_resignation_acceptance_mail', 'custom_self_declaration', 'custom_cancelled_chequepassbook', 'custom_highest_education_certificate__marksheet', 'custom_hr_compliance_form', 'custom_passport_size_photo', 'previous_exit_manager', 'aadhar_card_document', 'pan_card_document', 'previous_reports_to', 'previous_l1_manager', 'job_requisition', 'custom_requested_by_email', 'custom_requested_by_name', 'custom_number_of_children', 'custom_api_key', 'custom_api_secret', 'custom_abbreviation', 'custom_citizenship', 'custom_probation_period', 'custom_percentage_of_disability', 'custom_religion', 'custom_l2_manager_code', 'custom_hr_manager_code', 'custom_is_geo_fencing', 'custom_branch_address', 'custom_is_whatsapp_no', 'custom_is_geo_fencings', 'custom_aadhar__pan_linked_status']

	if get_emp:
		data1 = {}
		for row in get_emp:
			data = json.loads(row['data'])
			for i in data['changed']:
				if i[0] in get_emp_fields_list:
					data1.update()

		print(data1)


# @frappe.whitelist()
# def set_user_permission_for_holiday_list():
# 	print('**')
# 	get_emp = frappe.db.sql("""SELECT name, holiday_list, user_id from `tabEmployee` where status in ('Active', 'Resigned') """, as_dict =1)

# 	for row in get_emp:
# 		if row.get('user_id') != None and row.get('user_id') != '':
# 			if row.get('holiday_list') != None:
# 				if frappe.db.exists('User Permission', {'user':row.get('user_id'),'allow':'Holiday List'}):
# 					get_doc = frappe.get_doc('User Permission', {'user':row.get('user_id'), 'allow':'Holiday List'})
# 					frappe.db.sql("""delete from `tabUser Permission` where name = '{0}' """.format(get_doc.name))
# 					frappe.db.commit()
# 				elif not frappe.db.exists('User Permission', {'user':row.get('user_id'),'allow':'Holiday List', 'for_value':row.get('holiday_list')}):
# 					new_doc = frappe.new_doc('User Permission')
# 					new_doc.user = row.get('user_id')
# 					new_doc.allow = 'Holiday List'
# 					new_doc.for_value = row.get('holiday_list')
# 					new_doc.apply_to_all_doctypes = 1
# 					frappe.db.commit()
# 					new_doc.save(ignore_permissions=True)
# 				else:
# 					pass
# 			else:
# 				pass
# 		else:
# 			pass



@frappe.whitelist()
def update_enrollment():
	update_enrollment_for_pr()
	update_enrollment_for_set_end()
	

@frappe.whitelist()
def update_enrollment_for_pr():
	x = frappe.get_all("LMS Enrollment",filters={"progress":[">", 100]})
	for i in x:
		xx = frappe.get_doc("LMS Enrollment",i.name)
		xx.db_set("progress",100)

@frappe.whitelist()
def update_enrollment_for_set_end():
	lms_enroll_list = frappe.get_all("LMS Enrollment",filters={'progress':["=", 100], "custom_end_date": ["is", "not set"]})
	for i in lms_enroll_list:
		lms_enroll_doc = frappe.get_doc("LMS Enrollment",i.name)
		if lms_enroll_doc.current_lesson:
			course_progress_list = frappe.get_all("LMS Course Progress",filters={'member':lms_enroll_doc.member ,'lesson':lms_enroll_doc.current_lesson})
			if course_progress_list:
				for j in course_progress_list:
					course_progress_doc = frappe.get_doc("LMS Course Progress",j.name)
					# Format it to exclude microseconds
					formatted_timestamp = course_progress_doc.creation.strftime("%Y-%m-%d %H:%M:%S")
					lms_enroll_doc.db_set("custom_end_date",formatted_timestamp)

@frappe.whitelist()
def update_enrollment_from_quizsubmission():
	lms_enroll_list = frappe.get_all("LMS Enrollment",filters={'progress':["<", 100]})
	for i in lms_enroll_list:
		lms_enroll_doc = frappe.get_doc("LMS Enrollment",i.name)
		lms_submission_list = frappe.get_all("LMS Quiz Submission",filters={'course':lms_enroll_doc.course,'member':lms_enroll_doc.member},order_by="creation asc")
		if len(lms_submission_list)> 0:
			lms_submission = frappe.get_doc("LMS Quiz Submission", lms_submission_list[0].name)
			lms_enroll_doc.db_set("progress",100)
			lms_enroll_doc.db_set("custom_end_date",lms_submission.creation)



@frappe.whitelist()
def recover_progress_for_not_quiz_submission():
	lms_enroll_list = frappe.get_all("LMS Enrollment",filters={'course': 'Induction NBFC - Collections','progress': 100})
	n = 0
	for i in lms_enroll_list:
		n += 1
		lms_enroll_doc = frappe.get_doc("LMS Enrollment",i.name)
		if not frappe.db.exists("LMS Quiz Submission", {'member': lms_enroll_doc.member,'course':lms_enroll_doc.course}):
			lms_enroll_doc.db_set('progress',88.889)
			lms_enroll_doc.db_set('custom_end_date',None)
			frappe.db.commit()
			print("......rrrrrr...",lms_enroll_doc)
	print("........",n)










@frappe.whitelist()
def update_holidaylist():
	emp_list = frappe.get_all("Employee", filters={"holiday_list" :["is", "not set"] ,"status": ["in",["Active", "Resigned"]]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		if emp_doc.state:
			get_holiday = frappe.get_all('Holiday List', filters={'custom_state':emp_doc.state})
			if get_holiday:
				frappe.db.set_value("Employee", emp_doc.name, "holiday_list", get_holiday[0].name)
				ignore_permissions= True
				if emp_doc.user_id:
					holiday_user_permission_exists = frappe.db.exists(
						"User Permission", {"allow": "Holiday List", "for_value": get_holiday[0].name, "user": emp_doc.user_id})
					if not holiday_user_permission_exists:
						doc = frappe.get_doc(
							dict(
								doctype="User Permission",
								user = emp_doc.user_id,
								allow="Holiday List",
								for_value= get_holiday[0].name,
								is_default=0,
								applicable_for=None,
								apply_to_all_doctypes=1,
								hide_descendants=0,
							)).insert(ignore_permissions=ignore_permissions)


@frappe.whitelist()
def update_employee_status():
	today_date = today()
	xx = datetime.strptime(today_date,"%Y-%m-%d").date()

	todays_date = date.today()
	emp = frappe.db.sql("""SELECT name from `tabEmployee` where status = 'Resigned' and relieving_date < '{0}' and relieving_date is not NULL """.format(todays_date), as_dict=1)
	if emp:
		print("emp",emp)
		for i in emp:
			emp_doc = frappe.get_doc("Employee", i.get('name'))
			if not frappe.db.exists("Employee Separation", {'employee': emp_doc.name}):
				emp_doc.db_set("status","Inactive")
			elif frappe.db.exists("Employee Separation", {'employee': emp_doc.name, 'boarding_status' : 'Pending'}):
				emp_doc.db_set("status","Inactive")
			else:
				emp_doc.db_set("status","Inactive")

			if emp_doc.user_id:
				user_doc = frappe.get_doc("User", emp_doc.user_id)
				user_doc.db_set("enabled", 0)	
			frappe.db.commit()
	else:
		pass




@frappe.whitelist()
def create_attendance_for_leave_application():
	frappe.enqueue(method="vastu.vastu.scheduler.enqueue_create_attendance_for_leave_application",queue='long', timeout=6000 ,is_async=True)


@frappe.whitelist()
def enqueue_create_attendance_for_leave_application():
	# using current date of month fetch current year of first day of date & last day of date
	current_date = datetime.now().date()
	current_year = current_date.year
	first_day_of_current_year = date(current_year, 1, 1)
	last_day_of_current_year = date(current_year, 12, 31)

	leave_app_list = frappe.get_all("Leave Application", filters={'workflow_state':'Submitted', 'docstatus':0 ,'from_date':['between',(first_day_of_current_year, last_day_of_current_year)]})
	for i in leave_app_list:
		leave_app_doc = frappe.get_doc("Leave Application",i.name)
		leave_app_doc.db_set("docstatus",1)
		leave_app_doc.on_submit()


@frappe.whitelist()
def create_attendance_for_attendance_request():
	frappe.enqueue(method="vastu.vastu.scheduler.enqueue_create_attendance_for_attendance_request",queue='long', timeout=6000 ,is_async=True)

@frappe.whitelist()
def enqueue_create_attendance_for_attendance_request():
	# using current date of month fetch current year of first day of date & last day of date
	current_date = datetime.now().date()
	current_year = current_date.year
	first_day_of_current_year = date(current_year, 1, 1)
	last_day_of_current_year = date(current_year, 12, 31)

	emp_list = frappe.get_all("Employee",filters={'status': ['!=', 'Inactive']})
	for i in emp_list:
		att_request_list = frappe.get_all("Attendance Request", filters={'employee':i.name,'workflow_state':'Approved' , 'from_date':['between',(first_day_of_current_year,last_day_of_current_year)]})
		for req in att_request_list:
			req_doc = frappe.get_doc("Attendance Request", req.name)
			attendance_list = frappe.db.exists("Attendance", {'employee':req_doc.employee, 'attendance_request':req_doc.name})
			if not attendance_list:
				req_doc.on_submit()



@frappe.whitelist()
def update_resignation_docstatus():
	emp_list = frappe.db.sql("""SELECT name from `tabEmployee Resignation` where workflow_state = "Submitted" """, as_dict=1)
	for i in emp_list:
		frappe.db.set_value("Employee Resignation", i.name, "docstatus", 1)
		frappe.db.commit()
		
@frappe.whitelist()
def resignation_user_disable_for_passed_dated():
	frappe.enqueue(method="vastu.vastu.scheduler.resignation_user_disable_for_l1",queue='long',timeout=3000,is_async=True)
	frappe.enqueue(method="vastu.vastu.scheduler.resignation_user_disable_for_l2",queue='long',timeout=3000,is_async=True)
	

# @frappe.whitelist()
# def resignation_user_disable_for_l1():
# 	today_date = today()
# 	emp_resignation_list = frappe.db.sql("""SELECT name from `tabEmployee Resignation` where workflow_state = "Pending With L1" and expected_relieving_date < '{0}' """.format(today_date), as_dict=1)
# 	for i in emp_resignation_list:
# 		emp_resignation_doc = frappe.get_doc("Employee Resignation",i.name)
# 		emp_doc = frappe.get_doc("Employee",emp_resignation_doc.employee)
# 		emp_doc.db_set("relieving_date",emp_resignation_doc.expected_relieving_date)
# 		emp_doc.db_set("status","Inactive")
# 		emp_user = frappe.get_doc("User",emp_doc.user_id)
# 		emp_user.db_set("enabled",0)
# 		emp_resignation_doc.db_set('workflow_state','Submitted (Via System)')
# 		frappe.db.commit()

@frappe.whitelist()
def resignation_user_disable_for_l1():
    today_date = frappe.utils.today()
    
    emp_resignation_list = frappe.db.sql("""
        SELECT name,
               COALESCE(approved_relieving_date, expected_relieving_date) AS relieving_date
        FROM `tabEmployee Resignation`
        WHERE workflow_state = "Pending With L1"
          AND COALESCE(approved_relieving_date, expected_relieving_date) < %s
    """, today_date, as_dict=1)

    for i in emp_resignation_list:
        emp_resignation_doc = frappe.get_doc("Employee Resignation", i.name)

        # Use relieving_date from SQL (already coalesced)
        relieving_date = i.relieving_date

        emp_doc = frappe.get_doc("Employee", emp_resignation_doc.employee)
        emp_doc.db_set("relieving_date", relieving_date)
        emp_doc.db_set("status", "Inactive")

        if emp_doc.user_id:
            emp_user = frappe.get_doc("User", emp_doc.user_id)
            emp_user.db_set("enabled", 0)

        emp_resignation_doc.db_set('workflow_state', 'Submitted (Via System)')

    frappe.db.commit()

@frappe.whitelist()
def resignation_user_disable_for_l2():
	today_date = today()
	emp_resignation_list = frappe.db.sql("""SELECT name from `tabEmployee Resignation` where workflow_state = "Pending With L2" and approved_relieving_date < '{0}' """.format(today_date), as_dict=1)
	for i in emp_resignation_list:
		emp_resignation_doc = frappe.get_doc("Employee Resignation",i.name)
		emp_doc = frappe.get_doc("Employee",emp_resignation_doc.employee)
		emp_doc.db_set("relieving_date",emp_resignation_doc.approved_relieving_date)
		emp_doc.db_set("status","Inactive")
		emp_user = frappe.get_doc("User",emp_doc.user_id)
		emp_user.db_set("enabled",0)
		emp_resignation_doc.db_set('workflow_state','Submitted (Via System)')
		frappe.db.commit()


@frappe.whitelist()
def update_branch_user_permission():
	frappe.enqueue(method="vastu.vastu.scheduler.enqueue_update_branch_user_permission",queue='long',timeout=30000,is_async=True)

@frappe.whitelist()
def enqueue_update_branch_user_permission():
	update_branch_userid_permission()
	update_branch_l1manager_permission()
	update_branch_l2manager_permission()
	update_branch_hrmanager_permission()
	update_branch_exitmanager_permission()

def update_branch_userid_permission():
	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		ignore_permissions= True

		if emp_doc.branch:
			if emp_doc.user_id:
				brach_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Branch", "for_value": emp_doc.branch, "user": emp_doc.user_id})
				if not brach_user_permission_exists:
					doc = frappe.get_doc(
						dict(
							doctype="User Permission",
							user=emp_doc.user_id,
							allow="Branch",
							for_value=emp_doc.branch,
							is_default=0,
							applicable_for=None,
							apply_to_all_doctypes=1,
							hide_descendants=0,
						)).insert(ignore_permissions=ignore_permissions)

def update_branch_l1manager_permission():
	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		ignore_permissions= True

		if emp_doc.branch:
			if emp_doc.l1_manager:
				brach_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Branch", "for_value": emp_doc.branch, "user": emp_doc.l1_manager})
				if not brach_user_permission_exists:
					doc = frappe.get_doc(
						dict(
							doctype="User Permission",
							user=emp_doc.l1_manager,
							allow="Branch",
							for_value=emp_doc.branch,
							is_default=0,
							applicable_for=None,
							apply_to_all_doctypes=1,
							hide_descendants=0,
						)).insert(ignore_permissions=ignore_permissions)

def update_branch_l2manager_permission():
	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		ignore_permissions= True

		if emp_doc.branch:
			if emp_doc.l2_manager:
				brach_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Branch", "for_value": emp_doc.branch, "user": emp_doc.l2_manager})
				if not brach_user_permission_exists:
					doc = frappe.get_doc(
						dict(
							doctype="User Permission",
							user=emp_doc.l2_manager,
							allow="Branch",
							for_value=emp_doc.branch,
							is_default=0,
							applicable_for=None,
							apply_to_all_doctypes=1,
							hide_descendants=0,
						)).insert(ignore_permissions=ignore_permissions)

def update_branch_hrmanager_permission():
	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		ignore_permissions= True

		if emp_doc.branch:
			if emp_doc.hr_manager:
				brach_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Branch", "for_value": emp_doc.branch, "user": emp_doc.hr_manager})
				if not brach_user_permission_exists:
					doc = frappe.get_doc(
						dict(
							doctype="User Permission",
							user=emp_doc.hr_manager,
							allow="Branch",
							for_value=emp_doc.branch,
							is_default=0,
							applicable_for=None,
							apply_to_all_doctypes=1,
							hide_descendants=0,
						)).insert(ignore_permissions=ignore_permissions)

def update_branch_exitmanager_permission():
	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		ignore_permissions= True

		if emp_doc.branch:
			if emp_doc.exit_manager:
				brach_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Branch", "for_value": emp_doc.branch, "user": emp_doc.exit_manager})
				if not brach_user_permission_exists:
					doc = frappe.get_doc(
						dict(
							doctype="User Permission",
							user=emp_doc.exit_manager,
							allow="Branch",
							for_value=emp_doc.branch,
							is_default=0,
							applicable_for=None,
							apply_to_all_doctypes=1,
							hide_descendants=0,
						)).insert(ignore_permissions=ignore_permissions)



@frappe.whitelist()
def update_employee_user_permission():
	frappe.enqueue(method="vastu.vastu.scheduler.enqueue_update_employee_user_permission",queue='long',timeout=30000,is_async=True)

@frappe.whitelist()
def enqueue_update_employee_user_permission():
	update_l1manager_user_permission()
	update_l2manager_user_permission()
	update_hrmanager_user_permission()
	update_exitmanager_user_permission()
	
def update_l1manager_user_permission():
	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		ignore_permissions= True
	
		if emp_doc.l1_manager:
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": emp_doc.name, "user":emp_doc.l1_manager})
			if not employee_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=emp_doc.l1_manager,
						allow="Employee",
						for_value=emp_doc.name,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)
					
def update_l2manager_user_permission():
	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		ignore_permissions= True

		if emp_doc.l2_manager:
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": emp_doc.name, "user":emp_doc.l2_manager})
			if not employee_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=emp_doc.l2_manager,
						allow="Employee",
						for_value=emp_doc.name,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)

def update_hrmanager_user_permission():
	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		ignore_permissions= True

		if emp_doc.hr_manager:
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": emp_doc.name, "user":emp_doc.hr_manager})
			if not employee_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=emp_doc.hr_manager,
						allow="Employee",
						for_value=emp_doc.name,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)

def update_exitmanager_user_permission():
	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		ignore_permissions= True

		if emp_doc.exit_manager:
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": emp_doc.name, "user":emp_doc.exit_manager})
			if not employee_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user=emp_doc.exit_manager,
						allow="Employee",
						for_value=emp_doc.name,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)									




@frappe.whitelist()
def delete_previous_user_permission():
	delete_previous_userid_permission()
	delete_previous_l1manager_permission()
	delete_previous_l2manager_permission()
	delete_previous_hrmanager_permission()
	delete_previous_exitmanager_permission()

	
def delete_previous_userid_permission():
	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		ignore_permissions= True

		if emp_doc.branch:
			branch_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Branch", "for_value": emp_doc.branch, "user": emp_doc.user_id})
			if branch_user_permission_exists:
				branch_user_permission_name = frappe.db.get_value("User Permission", dict(user=emp_doc.user_id, allow="Branch", for_value=emp_doc.branch))
				frappe.delete_doc("User Permission", branch_user_permission_name, ignore_permissions =True)
	
def delete_previous_l1manager_permission():
	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		ignore_permissions= True

		if emp_doc.previous_l1_manager:
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": emp_doc.name, "user": emp_doc.previous_l1_manager})
			if employee_user_permission_exists:
				user_permission_name = frappe.db.get_value("User Permission", dict(user=emp_doc.previous_l1_manager, allow="Employee", for_value=emp_doc.name))
				frappe.delete_doc("User Permission", user_permission_name, ignore_permissions =True)

def delete_previous_l2manager_permission():
	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		ignore_permissions= True

		if emp_doc.previous_l2_manager:
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": emp_doc.name, "user": emp_doc.previous_l2_manager})
			if employee_user_permission_exists:
				user_permission_name = frappe.db.get_value("User Permission", dict(user=emp_doc.previous_l2_manager, allow="Employee", for_value=emp_doc.name))
				frappe.delete_doc("User Permission", user_permission_name, ignore_permissions =True)

def delete_previous_hrmanager_permission():
	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		ignore_permissions= True
	
		if emp_doc.previous_hr_manager:
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": emp_doc.name, "user": emp_doc.previous_hr_manager})
			if employee_user_permission_exists:
				user_permission_name = frappe.db.get_value("User Permission", dict(user=emp_doc.previous_hr_manager, allow="Employee", for_value=emp_doc.name))
				frappe.delete_doc("User Permission", user_permission_name, ignore_permissions =True)

def delete_previous_exitmanager_permission():
	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		ignore_permissions= True	

		if emp_doc.previous_exit_manager:
			employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": emp_doc.name, "user": emp_doc.previous_exit_manager})
			if employee_user_permission_exists:
				user_permission_name = frappe.db.get_value("User Permission", dict(user=emp_doc.previous_exit_manager, allow="Employee", for_value=emp_doc.name))
				frappe.delete_doc("User Permission", user_permission_name, ignore_permissions =True)			





# @frappe.whitelist()
# def leave_allocation_for_onprobation_employee_joining_date():
# 	frappe.enqueue(method="vastu.vastu.scheduler.enqueue_leave_allocation_for_onprobation_employee",queue='long',timeout=30000,is_async=True)

# @frappe.whitelist()
# def enqueue_leave_allocation_for_onprobation_employee():
# 	#Testing Scheduler
# 	vastu_setting = frappe.get_single("Vastu Settings")
# 	vastu_setting.db_set("leave_allocation", frappe.utils.now())

# 	current_date = datetime.now().date()
# 	#using current date of month fetch first day of date & last day of date
# 	first_day = current_date.replace(day=1)
# 	last_day = current_date.replace(day=calendar.monthrange(current_date.year, current_date.month)[1])
	
# 	# using current date of month fetch current year of first day of date & last day of date
# 	current_year = current_date.year
# 	first_day_of_current_year = date(current_year, 1, 1)
# 	last_day_of_current_year = date(current_year, 12, 31)

# 	# using current date fetch next month of first day
# 	next_month = current_date.replace(day=28) + timedelta(days=4)  
# 	first_day_next_month = next_month.replace(day=1)

# 	emp_list = frappe.get_all("Employee",filters={'date_of_joining':['between',(first_day,last_day)],'status':'Active' ,'confirmation_status':'On Probation'})
# 	for i in emp_list:
# 		emp_doc = frappe.get_doc("Employee",i.name)
# 		new_leave_allocation = frappe.new_doc("Leave Allocation")
# 		new_leave_allocation.employee = emp_doc.name
# 		new_leave_allocation.leave_type = "Privilege Leave for Employees on Probation"
# 		new_leave_allocation.new_leaves_allocated = 1
# 		new_leave_allocation.from_date = first_day_next_month
# 		new_leave_allocation.to_date = last_day_of_current_year
# 		new_leave_allocation.save()
# 		new_leave_allocation.submit()



# @frappe.whitelist()
# def expired_passed_leave_allocation():
# 	leave_allocation = frappe.get_all("Leave Allocation",filters={'leave_type':'Privilege Leave for Confirmed Employees', 'from_date':['between',('2025-01-01','2025-12-31')]})
# 	for i in leave_allocation:
# 		leave_allocation_doc = frappe.get_doc("Leave Allocation",i.name)
# 		leave_allocation_probation = frappe.db.exists("Leave Allocation", {'employee':leave_allocation_doc.employee,'leave_type':'Privilege Leave for Employees on Probation', 'from_date':['between',('2025-01-01','2025-12-31')]})
# 		if leave_allocation_probation:
# 			leave_ledger_entry = frappe.get_all('Leave Ledger Entry', filters={'transaction_name': leave_allocation_probation, 'is_carry_forward': 0})
# 			for i in leave_ledger_entry:
# 				leave_ledger_doc = frappe.get_doc("Leave Ledger Entry",i.name)
# 				leave_ledger_doc.db_set('is_expired',1)



@frappe.whitelist()
def leave_allocation_for_onprobation_employee_everymonth():
	frappe.enqueue(method="vastu.vastu.scheduler.enqueue_leave_allocation_for_onprobation_employee_everymonth",queue='long',timeout=30000,is_async=True)

@frappe.whitelist()
def enqueue_leave_allocation_for_onprobation_employee_everymonth():
	current_date = datetime.now().date()

	# using current date of month fetch first day of date & last day of date
	first_day = current_date.replace(day=1)
	last_day = current_date.replace(day=calendar.monthrange(current_date.year, current_date.month)[1])

	#using current date fetch First day of the previous month & Last day of the previous month
	first_day_last_month = (current_date.replace(day=1) - timedelta(days=1)).replace(day=1)
	last_day_last_month = current_date.replace(day=1) - timedelta(days=1)

	#using current date fetch First day of the current Year & Last day of the current Year
	current_year = datetime.now().year
	first_date_1 = datetime(current_year, 1, 1)
	last_date_2 = datetime(current_year, 12, 31)

	emp_list = frappe.get_all("Employee",filters={'status':'Active' ,'confirmation_status':'On Probation','date_of_joining':['between',(first_day_last_month, last_day_last_month)]})
	x = []

	leave_period_list = frappe.get_all("Leave Period",filters={'from_date':['between',(first_date_1,last_date_2)],'to_date':['between',(first_date_1,last_date_2)]},order_by="creation asc",limit_page_length=1)
	if leave_period_list:
		for i in leave_period_list:
			leave_period_Doc = frappe.get_doc("Leave Period", i.name)
		
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee",i.name)
		leave_policy_assignment = frappe.db.exists("Leave Policy Assignment",{'employee':emp_doc.name,'leave_policy':'HR-LPOL-2024-00002','leave_period':'HR-LPR-2024-00003'})
		if leave_policy_assignment:
			leave_assign_doc = frappe.get_doc("Leave Policy Assignment",leave_policy_assignment)
			x.append(leave_assign_doc.employee)
		else:
			leave_policy_assign = frappe.new_doc("Leave Policy Assignment")	
			leave_policy_assign.employee = emp_doc.name
			leave_policy_assign.leave_policy = 'HR-LPOL-2024-00002'
			leave_policy_assign.carry_forward = 1
			leave_policy_assign.assignment_based_on = 'Leave Period'
			leave_policy_assign.leave_period = leave_period_Doc.name
			leave_policy_assign.effective_from = leave_period_Doc.from_date
			leave_policy_assign.effective_to = leave_period_Doc.to_date
			leave_policy_assign.save()
			leave_policy_assign.submit()


# @frappe.whitelist()
# def create_leave_policy_assignment():
# 	frappe.enqueue(method="vastu.vastu.scheduler.enqueue_create_leave_policy_assignment",queue='long',timeout=30000,is_async=True)

# @frappe.whitelist()
# def enqueue_create_leave_policy_assignment():
# 	emp_list = frappe.get_all("Employee",filters={'status':'Active' ,'confirmation_status':'On Probation','date_of_joining':['between',('2025-01-01','2025-02-28')]})
# 	for i in emp_list:
# 		emp_doc = frappe.get_doc("Employee",i.name)
# 		leave_allocation = frappe.db.exists("Leave Allocation",{'employee':emp_doc.name,'leave_type':'Privilege Leave for Employees on Probation','from_date':['between',('2025-01-01','2025-12-31')]})
# 		if leave_allocation:
# 			pass
# 		else:
# 			leave_policy_assignment = frappe.db.exists("Leave Policy Assignment",{'employee':emp_doc.name,'leave_policy':'HR-LPOL-2024-00002','leave_period':'HR-LPR-2024-00003'})
# 			if not leave_policy_assignment:
# 				leave_policy_assign = frappe.new_doc("Leave Policy Assignment")	
# 				leave_policy_assign.employee = emp_doc.name
# 				leave_policy_assign.leave_policy = 'HR-LPOL-2024-00002'
# 				leave_policy_assign.carry_forward = 1
# 				leave_policy_assign.assignment_based_on = 'Leave Period'
# 				leave_policy_assign.leave_period = 'HR-LPR-2024-00003'
# 				leave_policy_assign.effective_from = '2025-01-01'
# 				leave_policy_assign.effective_to = '2025-12-31'
# 				leave_policy_assign.save()
# 				leave_policy_assign.submit()




@frappe.whitelist()
def leave_allocation_for_floating_leave_joiningdate():
	frappe.enqueue(method="vastu.vastu.scheduler.enqueue_leave_allocation_for_floating_leave_joiningdate",queue='long',timeout=30000,is_async=True)

@frappe.whitelist()
def enqueue_leave_allocation_for_floating_leave_joiningdate():

	current_date = datetime.now().date()

	#using current date of month fetch first day of date & last day of date
	first_day = current_date.replace(day=1)
	last_day = current_date.replace(day=calendar.monthrange(current_date.year, current_date.month)[1])

	# # using current date of month fetch current year of first day of date & last day of date
	current_year = current_date.year
	last_day_of_current_year = date(current_year, 12, 31)

	emp_list = frappe.get_all("Employee",filters={'date_of_joining':['between',(first_day,last_day)],'status':'Active'})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee",i.name)

		new_leave_allocation = frappe.new_doc("Leave Allocation")
		new_leave_allocation.employee = emp_doc.name
		new_leave_allocation.leave_type = "Floating Holiday"
		new_leave_allocation.new_leaves_allocated = 2
		new_leave_allocation.from_date = emp_doc.date_of_joining
		new_leave_allocation.to_date = last_day_of_current_year
		new_leave_allocation.save()
		new_leave_allocation.submit()



# @frappe.whitelist()
# def leave_allocation_for_floating_leave():
# 	current_date = datetime.now().date()

# 	#using current date of month fetch first day of date & last day of date
# 	first_day = current_date.replace(day=1)
# 	last_day = current_date.replace(day=calendar.monthrange(current_date.year, current_date.month)[1])

# 	# using current date of month fetch current year of first day of date & last day of date
# 	current_year = current_date.year
# 	first_day_of_current_year = date(current_year, 1, 1)
# 	last_day_of_current_year = date(current_year, 12, 31)

# 	emp_list = frappe.get_all("Employee",filters={'status':'Active'})
# 	for i in emp_list:
# 		emp_doc = frappe.get_doc("Employee",i.name)
# 		floating_leave_allocation_exists = frappe.db.exists("Leave Allocation", 
# 				{'employee':emp_doc.employee, 'leave_type':'Floating Holiday', 'from_date':['between',(first_day_of_current_year,last_day_of_current_year)] })
# 		if not floating_leave_allocation_exists:
# 			from_date = None
# 			if emp_doc.date_of_joining >= first_day:
# 				from_date = emp_doc.date_of_joining
# 			else:
# 				from_date = first_day

# 			new_leave_allocation = frappe.new_doc("Leave Allocation")
# 			new_leave_allocation.employee = emp_doc.name
# 			new_leave_allocation.leave_type = "Floating Holiday"
# 			new_leave_allocation.new_leaves_allocated = 2
# 			new_leave_allocation.from_date = from_date
# 			new_leave_allocation.to_date = last_day_of_current_year
# 			new_leave_allocation.save()
# 			new_leave_allocation.submit()


@frappe.whitelist()
def update_attendance_via_vs(attendance_date):
	batch_size = 200
	get_emp_checkin = frappe.db.sql("""SELECT name, time, employee, employee_name  FROM `tabEmployee Checkin`  WHERE date(time) >= DATE_SUB('{0}', INTERVAL 7 DAY)  AND date(time) < '{0}' ORDER BY time DESC""".format(attendance_date), as_dict=1)	
	total_employees = len(get_emp_checkin)
	batches = (total_employees + batch_size - 1) // batch_size
	for batch in range(batches):
		batch_start = batch * batch_size
		batch_end = batch_start + batch_size
		emp = get_emp_checkin[batch_start:batch_end]
		frappe.enqueue(method="vastu.vastu.scheduler.employee_backdated_attendance_via_vs",employees=emp,queue='long',timeout=6000)


@frappe.whitelist()
def employee_backdated_attendance_via_vs(employees=None):
	for row in employees:
		date1 = (row.get('time')).date()
		get_attendance = frappe.db.sql("""SELECT name, employee,employee_name, status from `tabAttendance` where date(attendance_date) = '{0}' and employee = '{1}' and docstatus = 1 """.format(date1, row.get('employee')), as_list=1)
		if get_attendance:
			if get_attendance[0][3] == 'Absent':
				frappe.db.set_value('Attendance', {'name':get_attendance[0][0]}, 'status', 'Present')
				frappe.db.commit()
			elif get_attendance[0][3] == 'Present':
				pass
			elif get_attendance[0][3] == 'On Leave':
				pass
			elif get_attendance[0][3] == 'Work from Home':
				pass
		else:
			try:
				get_company = frappe.get_value('Employee', {'name':row.get('employee')}, 'company')
				get_shift = frappe.get_value('Employee', {'name':row.get('employee')}, 'default_shift')
				attendance = frappe.new_doc('Attendance')
				attendance.employee = row.get('employee')
				attendance.employee_name = row.get('employee_name')
				attendance.attendance_date = str(date1)
				attendance.status = 'Present'
				attendance.company = get_company
				if get_shift:
					attendance.shift = get_shift
				attendance.save(ignore_permissions=True)
				attendance.submit()
				frappe.db.commit()
			except Exception as e:
				frappe.log_error("Error", e)


@frappe.whitelist()
def set_attendance_marked_for_exesiting_records():
	get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-01-01' AND '2025-03-01' """,as_dict=1)
	for i in get_emp_checkins:
		emp_checkin = frappe.get_doc("Employee Checkin",i.name)
		formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
		attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
		if attendance_exists:
			emp_checkin.db_set('attendance',attendance_exists)
			emp_checkin.db_set('skip_auto_attendance',1)
			frappe.db.commit()



# @frappe.whitelist()
# def approve_backdated_leave_application():
# 	leave_app = frappe.get_all("Leave Application", filters={'workflow_state':['in',['Pending With L1', 'Pending With L2']],'from_date':['<=','2024-12-31'],'leave_type':'Privilege Leave for Confirmed Employees'})
# 	for i in leave_app:
# 		leave_doc = frappe.get_doc("Leave Application",i.name)
# 		leave_allocation_exists = frappe.db.exists("Leave Allocation", {'employee':leave_doc.employee, 'leave_type':'Privilege Leave for Confirmed Employees', 'from_date':'2025-01-01','to_date':'2025-12-31'})
# 		if leave_allocation_exists:
# 			leave_application_list = frappe.get_all("Leave Application", filters = {'employee':leave_doc.employee, 'leave_type':'Privilege Leave for Confirmed Employees'})
# 			allow_delete = 1
# 			leave_allocation_doc = frappe.get_doc("Leave Allocation", leave_allocation_exists)
# 			for i in leave_application_list:
# 				leave_application_doc = frappe.get_doc("Leave Application",i.name)
# 				leave_from_date =  datetime.strptime("2025-01-01", "%Y-%m-%d").date()
# 				if leave_application_doc.from_date >= leave_from_date or leave_application_doc.to_date >= leave_from_date:
# 					allow_delete = 0
# 					continue
# 			if allow_delete == 1:
# 				if leave_allocation_doc.docstatus == 1: 
# 					leave_allocation_doc.cancel()
# 				frappe.delete_doc("Leave Allocation", leave_allocation_exists, ignore_permissions =True)





# @frappe.whitelist()
# def approve_backdated_leave_application_1():
# 	leave_app = frappe.get_all("Leave Application", filters={'workflow_state':['in',['Pending With L1', 'Pending With L2']],'from_date':['<=','2024-12-31'],'leave_type':'Privilege Leave for Employees on Probation'})
# 	for i in leave_app:
# 		leave_doc = frappe.get_doc("Leave Application",i.name)
# 		leave_allocation_exists = frappe.db.exists("Leave Allocation", {'employee':leave_doc.employee, 'leave_type':'Privilege Leave for Employees on Probation', 'from_date':'2025-01-01','to_date':'2025-12-31'})
# 		if leave_allocation_exists:
# 			leave_application_list = frappe.get_all("Leave Application", filters = {'employee':leave_doc.employee, 'leave_type':'Privilege Leave for Employees on Probation'})
# 			allow_delete = 1
# 			leave_allocation_doc = frappe.get_doc("Leave Allocation", leave_allocation_exists)
# 			for i in leave_application_list:
# 				leave_application_doc = frappe.get_doc("Leave Application",i.name)
# 				leave_from_date =  datetime.strptime("2025-01-01", "%Y-%m-%d").date()
# 				if leave_application_doc.from_date >= leave_from_date or leave_application_doc.to_date >= leave_from_date:
# 					allow_delete = 0
# 					continue
# 			if allow_delete == 1:
# 				if leave_allocation_doc.docstatus == 1: 
# 					leave_allocation_doc.cancel()
# 				frappe.delete_doc("Leave Allocation", leave_allocation_exists, ignore_permissions =True)


# @frappe.whitelist()
# def approve_backdated_leave_application():
# 	leave_app = frappe.get_all("Leave Application",
# 				filters={'workflow_state':['in',['Pending With L1', 'Pending With L2']],'from_date':['<=','2024-12-31'],'leave_type':'Privilege Leave for Employees on Probation'})
# 	for i in leave_app:
# 		print(i.name)
# 		leave_doc = frappe.get_doc("Leave Application",i.name)
# 		leave_allocation_exists = frappe.db.exists("Leave Allocation", {'employee':leave_doc.employee, 'leave_type':'Privilege Leave for Employees on Probation', 'from_date':'2025-01-01','to_date':'2025-12-31'})
# 		if not leave_allocation_exists:
# 			leave_doc.db_set('status','Approved')
# 			leave_doc.db_set('workflow_state','Submitted')
# 			leave_doc.on_submit()

# @frappe.whitelist()
# def approve_backdated_leave_application():
# 	leave_app = frappe.get_all("Leave Application",
# 				filters={'workflow_state':['in',['Pending With L1', 'Pending With L2']],'from_date':['<=','2024-12-31'],'leave_type':'Privilege Leave for Confirmed Employees'})
# 	for i in leave_app:

# 		leave_doc = frappe.get_doc("Leave Application",i.name)
# 		leave_allocation_exists = frappe.db.exists("Leave Allocation", {'employee':leave_doc.employee, 'leave_type':'Privilege Leave for Confirmed Employees', 'from_date':'2025-01-01','to_date':'2025-12-31'})
# 		if not leave_allocation_exists:
# 			leave_doc.db_set('status','Approved')
# 			leave_doc.db_set('workflow_state','Submitted')
# 			leave_doc.on_submit()
# 			print("..........2..........")

# @frappe.whitelist()
# def approve_backdated_leave_application():
# 	leave_app = frappe.get_all("Leave Application",filters={'workflow_state':['in',['Pending With L1', 'Pending With L2']],'from_date':['<=','2024-12-31'],'leave_type':'Paternity Leave'})
# 	for i in leave_app:
# 		leave_doc = frappe.get_doc("Leave Application",i.name)
# 		leave_doc.db_set('status','Approved')
# 		leave_doc.db_set('workflow_state','Submitted')
# 		leave_doc.on_submit()
# 		print("...........2.....")




# @frappe.whitelist()
# def backdate_attendance():
# 	start_date = datetime(2024, 5, 30)
# 	end_date = datetime(2025, 1, 17)
# 	date_range = [(start_date + timedelta(days=i)).date() for i in range((end_date - start_date).days + 1)]
# 	holiday_list = "Madhya Pradesh Holiday List 2025"
# 	old_holiday_list = "Madhya Pradesh Holiday List"
# 	# x = ['09428']
# 	emp_list = frappe.get_all("Employee", fields=['employee', 'company', 'employee_name', 'default_shift'], filters={'name':'09428'})
# 	for emp in emp_list:
# 		attendance_dates = frappe.get_all(
# 			"Attendance",
# 			filters={
# 				"employee": emp['employee'],
# 				"attendance_date": ["between", [start_date, end_date]]
# 			},
# 			fields=["attendance_date"]
# 		)
# 		marked_dates = {att["attendance_date"] for att in attendance_dates}
# 		missing_dates = [date for date in date_range if date not in marked_dates]
# 		holidays = frappe.get_all("Holiday", {'parent': old_holiday_list, "holiday_date":["between", [start_date, end_date]]}, ['holiday_date'])
# 		holiday_dates = {holiday["holiday_date"] for holiday in holidays}
# 		leaves = frappe.get_all("Leave Application", {'employee': emp['employee'], "from_date":["between", [start_date, end_date]], "status": "Approved"}, ['from_date', 'to_date'])
# 		leave_dates = {(leave["from_date"], leave["to_date"]) for leave in leaves}
# 		for date in missing_dates:
# 			if date not in holiday_dates and (date, date) not in leave_dates:
# 				emp_checkin = frappe.get_all("Employee Checkin", {"employee": emp['employee'], "time": ["between", [f"{date} 00:00:00", f"{date} 23:59:59"]]},limit=1)
# 				if emp_checkin:
# 				# if frappe.db.exists("Employee Checkin", {"employee": emp['employee'], "time": ["between", [f"{date} 00:00:00", f"{date} 23:59:59"]]}):
# 					attendance = frappe.new_doc("Attendance")
# 					attendance.employee = emp['employee']
# 					attendance.employee_name = emp['employee_name']
# 					attendance.attendance_date = str(date)
# 					attendance.status = "Present"
# 					attendance.company = emp.get('company')
# 					attendance.save(ignore_permissions=True)
# 					attendance.submit()
# 					frappe.db.commit()	
# 					frappe.db.set_value("Employee Checkin",emp_checkin[0]['name'],'attendance',attendance.name)
# 					frappe.db.commit()


# 		absent_attendance = frappe.get_all(
# 			"Attendance",
# 			filters={
# 				"employee": emp["employee"],
# 				"status": "Absent",
# 				"attendance_date": ["between", [start_date, end_date]]
# 			})
# 		for att in absent_attendance:
# 			if frappe.db.exists("Employee Checkin", {"employee": emp["employee"], "time": ["between", [f"{att.attendance_date} 00:00:00", f"{att.attendance_date} 23:59:59"]]}):
# 				frappe.db.set_value("Attendance", att.name, "status", "Present")
# 				frappe.db.commit()			

		

@frappe.whitelist()
def delete_cancelled_leavea_aaplication():
	leave_app = frappe.get_all("Leave Application",filters={'docstatus': 2, 'amended_from':['is','not set']})
	for i in leave_app:
		if not frappe.db.exists("Leave Application",{'amended_from':i.name}):
			attendance_list = frappe.get_all("Attendance",filters={'leave_application':i.name,})
			if attendance_list:
				att = []
				for j in attendance_list:
					att.append(j.name)
				emp_checkin = frappe.get_all("Employee Checkin", filters={'attendance':['in',att]})
				if emp_checkin:
					pass
				else:
					for n in att:
						frappe.delete_doc("Attendance", n, ignore_permissions =True)	

					frappe.delete_doc("Leave Application", i.name, ignore_permissions =True)
			else:
				frappe.delete_doc("Leave Application", i.name, ignore_permissions =True)



@frappe.whitelist()
def backdate_attendance():
	start_date = datetime(2024, 10, 1)
	end_date = datetime(2025, 1, 17)
	date_range = [(start_date + timedelta(days=i)).date() for i in range((end_date - start_date).days + 1)]
	holiday_list = "Rajasthan Holiday List 2025"
	old_holiday_list = "Rajasthan Holiday List"
	# x = ['10826', '07781', '07645']
	emp_list = frappe.get_all("Employee", fields=['employee', 'company', 'employee_name', 'default_shift'], filters={'holiday_list': ["in", [old_holiday_list, holiday_list]], 'status': ['!=', 'Inactive']})
	print("----------------", len(emp_list))
	xx = 1
	for emp in emp_list:
		print("---", xx , "---", emp['employee'])
		xx += 1
		delete_attendance(emp['employee'])
		emp_checkin_fix(emp['employee'])
		attendance_dates = frappe.get_all(
			"Attendance",
			filters={
				"employee": emp['employee'],
				"attendance_date": ["between", [start_date, end_date]]
			},
			fields=["attendance_date"]
		)
		marked_dates = {att["attendance_date"] for att in attendance_dates}
		missing_dates = [date for date in date_range if date not in marked_dates]
		holidays = frappe.get_all("Holiday", {'parent': ["in",[old_holiday_list, holiday_list] ] , "holiday_date":["between", [start_date, end_date]]}, ['holiday_date'])
		holiday_dates = {holiday["holiday_date"] for holiday in holidays}
		leaves = frappe.get_all("Leave Application", {'employee': emp['employee'], "from_date":["between", [start_date, end_date]], "status": "Approved"}, ['from_date', 'to_date'])
		leave_dates = {(leave["from_date"], leave["to_date"]) for leave in leaves}
		emp_doc = frappe.get_doc("Employee", emp['employee'])
		for date in missing_dates:
			if date not in holiday_dates and (date, date) not in leave_dates and date >= emp_doc.date_of_joining:
				emp_checkin = frappe.get_all("Employee Checkin", {"employee": emp['employee'], "time": ["between", [f"{date} 00:00:00", f"{date} 23:59:59"]]},limit=1)
				if emp_checkin:
				# if frappe.db.exists("Employee Checkin", {"employee": emp['employee'], "time": ["between", [f"{date} 00:00:00", f"{date} 23:59:59"]]}):
					attendance = frappe.new_doc("Attendance")
					attendance.employee = emp['employee']
					attendance.employee_name = emp['employee_name']
					attendance.attendance_date = str(date)
					attendance.status = "Present"
					attendance.company = emp.get('company')
					attendance.save(ignore_permissions=True)
					attendance.submit()
					frappe.db.commit()  
					frappe.db.set_value("Employee Checkin",emp_checkin[0]['name'],'attendance',attendance.name)
					frappe.db.commit()
				else:
					attendance = frappe.new_doc("Attendance")
					attendance.employee = emp['employee']
					attendance.employee_name = emp['employee_name']
					attendance.attendance_date = str(date)
					attendance.status = "Absent"
					attendance.company = emp.get('company')
					attendance.save(ignore_permissions=True)
					attendance.submit()
					frappe.db.commit()  
					frappe.db.set_value("Employee Checkin",emp_checkin[0]['name'],'attendance',attendance.name)
					frappe.db.commit()
		# absent_attendance = frappe.get_all(
		# 	"Attendance",
		# 	filters={
		# 		"employee": emp["employee"],
		# 		"status": "Absent",
		# 		"attendance_date": ["between", [start_date, end_date]]
		# 	})
		# for att in absent_attendance:
		# 	if frappe.db.exists("Employee Checkin", {"employee": emp["employee"], "time": ["between", [f"{att.attendance_date} 00:00:00", f"{att.attendance_date} 23:59:59"]]}):
		# 		frappe.db.set_value("Attendance", att.name, "status", "Present")
		# 		frappe.db.commit()


@frappe.whitelist()
def set_absconding_dates():
	absconding_list = frappe.get_all("Employee Absconding",filters={'workflow_state':'Sent 2nd Warning','first_warning':['is','not set']})
	for i in absconding_list:
		absconding_doc = frappe.get_doc("Employee Absconding",i.name)
		formatted_timestamp = absconding_doc.creation.strftime("%Y-%m-%d")
		future_date = absconding_doc.first_warning + timedelta(days=3)
		absconding_doc.db_set('first_warning',formatted_timestamp)
		absconding_doc.db_set('second_warning',future_date)
		frappe.db.commit()

@frappe.whitelist()
def set_attendance_request():
	holiday_list = "Rajasthan Holiday List 2025"
	old_holiday_list = "Rajasthan Holiday List"
	emp_list = frappe.get_all("Employee", fields=['employee', 'company', 'employee_name', 'default_shift'], filters={'holiday_list': ["in", [old_holiday_list, holiday_list]], 'status': ['!=', 'Inactive']})
	print(".........",len(emp_list))
	for j in emp_list:
		approved_requests = frappe.get_all("Attendance Request",filters={'employee':j['employee'],'workflow_state':['in',['Submitted','Approved']], 'from_date': ["between",  (datetime(2024, 11, 1), datetime(2024, 12, 31))]})
		print(".........",approved_requests)
		for req in approved_requests:
			req_doc = frappe.get_doc("Attendance Request", req.name)
			req_doc.on_submit()
			print("........Successfully........")


# @frappe.whitelist()
# def deduction_total_leave_days_for_holiday_and_weekoff_days():
# 	print("........222222..................................")
# 	from vastu.vastu.custom_scripts.leave_application.leave_application import custom_get_number_of_leave_days

# 	leave_application = frappe.get_all("Leave Application", filters={'workflow_state': ['in',['Pending With L1','Pending With L2']]})
# 	for i in leave_application:
# 		leave_application_doc = frappe.get_doc("Leave Application",i.name)
# 		if leave_application_doc.from_date and leave_application_doc.to_date:
# 			x = custom_get_number_of_leave_days(
# 				leave_application_doc.employee,
# 				leave_application_doc.leave_type,
# 				leave_application_doc.from_date,
# 				leave_application_doc.to_date,
# 				leave_application_doc.half_day,
# 				leave_application_doc.half_day_date,
# 			)
# 			leave_application_doc.db_set('total_leave_days',x, update_modified=False)
# 			frappe.db.commit()


@frappe.whitelist()
def test():
	# Set Progress 100 and End date for which has created LMS submission(completed Assessment)
	lms_enroll_list = frappe.get_all("LMS Enrollment",filters={'course':['in',['Induction HFC - Credit & Risk','The Power of Concise Communication']],'custom_end_date':['is','not set']})
	for i in lms_enroll_list:
		lms_enroll_doc = frappe.get_doc("LMS Enrollment",i.name)
		lms_submission_list = frappe.get_all("LMS Quiz Submission",filters={'course':lms_enroll_doc.course,'member':lms_enroll_doc.member},order_by="creation asc")
		if len(lms_submission_list)> 0:
			lms_submission = frappe.get_doc("LMS Quiz Submission", lms_submission_list[0].name)
			lms_enroll_doc.db_set("progress",100)
			lms_enroll_doc.db_set("custom_end_date",lms_submission.creation)


# Set Progress 100 for which has PDF link
@frappe.whitelist()
def test_1():
	lms_enroll_list = frappe.get_all("LMS Enrollment",filters={'course':'kyc-aml','progress':0})
	for i in lms_enroll_list:
		lms_enroll_doc = frappe.get_doc("LMS Enrollment",i.name)
		lms_progress_list = frappe.get_all("LMS Course Progress",filters={'course':lms_enroll_doc.course,'member':lms_enroll_doc.member})
		if len(lms_progress_list)> 0:
			lms_enroll_doc.db_set("progress",50)



# @frappe.whitelist()
# def tetsting_for_member_type_lms_enrollments():
# 	lms_enroll_list = frappe.get_all("LMS Enrollment",filters={'member_type':'Staff'})
# 	for i in lms_enroll_list:
# 		lms_enroll_doc = frappe.get_doc("LMS Enrollment", i.name)
# 		x = lms_enroll_doc.member_type
# 		lms_enroll_doc.db_set("custom_member_type_1",x)
# 		lms_enroll_doc.validate()
# 		print(".........",x)

# @frappe.whitelist()
# def set_shift_att():
# 	att_list = frappe.get_all("Attendance",filters={'shift':['is','not set']})
# 	for i in att_list:
# 		frappe.db.set_value("Attendance", i.name, "shift", 'Normal')
# 		frappe.db.commit()

# @frappe.whitelist()
# def del_leave_ledger_wellness():
# 	x = ['05837','03235','V1602','VF293','11108','10894','07545','04272','10262','06948','09014','06278','05338','V1896','05680','V3412','10801','V3289','03137','06845','08038','03577',]
# 	leave_app_list = frappe.get_all("Leave Application",filters={'employee':['not in',x],'leave_type':'Wellness Leave','from_date': ["between", ('2025-02-1', '2025-02-28')]})
# 	for i in leave_app_list:
# 		leave_doc = frappe.get_doc("Leave Application",i.name)
# 		leave_ledger_entry = frappe.db.exists('Leave Ledger Entry',{'transaction_name': leave_doc.name, 'is_carry_forward': 1})
# 		if leave_ledger_entry:
# 			ledge = frappe.get_doc("Leave Ledger Entry",leave_ledger_entry)
# 			ledge.db_set('is_expired',1)
# 			ledge.cancel()
			
	
@frappe.whitelist()
def update_employee_manager_details():
	emp_list = frappe.get_all("Employee",filters={'status':['!=','Inactive']})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee",i.name)
		leave_app = frappe.db.exists('Leave Application', {'employee':emp_doc.employee})
		if leave_app:
			leave_application = frappe.get_doc("Leave Application",leave_app)
			leave_application.db_set("custom_l1_manager",emp_doc.l1_manager)
			leave_application.db_set("custom_l1_manager_name",emp_doc.reports_to_name)
			leave_application.db_set("custom_l2_manager",emp_doc.l2_manager)
			leave_application.db_set("custom_l1_manager_name",emp_doc.l2_manager_name)
			leave_application.db_set("custom_hr_manager",emp_doc.hr_manager)
			leave_application.db_set("custom_hr_manager_name",emp_doc.hr_manager_name)
			frappe.db.commit()

		emp_resign = frappe.db.exists('Employee Resignation', {'employee':emp_doc.employee})
		if emp_resign:
			emp_resignation = frappe.get_doc("Employee Resignation",emp_resign)
			emp_resignation.db_set("l1_manager",emp_doc.l1_manager)
			emp_resignation.db_set("l1_manager_name",emp_doc.reports_to_name)
			emp_resignation.db_set("l2_manager",emp_doc.l2_manager)
			emp_resignation.db_set("l2_manager_name",emp_doc.l2_manager_name)
			emp_resignation.db_set("hr_manager",emp_doc.hr_manager)
			emp_resignation.db_set("hr_manager_name",emp_doc.hr_manager_name)
			frappe.db.commit()

		emp_confim = frappe.db.exists('Employee Confirmation', {'employee':emp_doc.employee})
		if emp_confim:
			emp_confimation = frappe.get_doc("Employee Confirmation",emp_confim)
			emp_confimation.db_set("l1_manager",emp_doc.l1_manager)
			emp_confimation.db_set("l1_manager_name",emp_doc.reports_to_name)
			emp_confimation.db_set("l2_manager",emp_doc.l2_manager)
			emp_confimation.db_set("l2_manager_name",emp_doc.l2_manager_name)
			emp_confimation.db_set("hr_manager",emp_doc.hr_manager)
			emp_confimation.db_set("hr_manager_name",emp_doc.hr_manager_name)
			frappe.db.commit()


		emp_recod_upt = frappe.db.exists('Employee Record Update', {'employee':emp_doc.employee})
		if emp_recod_upt:
			emp_record_update = frappe.get_doc("Employee Record Update",emp_recod_upt)
			emp_record_update.db_set("l1_manager",emp_doc.l1_manager)
			emp_record_update.db_set("l1_manager_name",emp_doc.reports_to_name)
			emp_record_update.db_set("hr_manager",emp_doc.hr_manager)
			emp_record_update.db_set("hr_manager_name",emp_doc.hr_manager_name)
			frappe.db.commit()


		att_reqst = frappe.db.exists('Attendance Request', {'employee':emp_doc.employee})
		if att_reqst:
			att_request = frappe.get_doc("Attendance Request",att_reqst)
			att_request.db_set("custom_l1_manager",emp_doc.l1_manager)
			att_request.db_set("custom_l1_mnager_name",emp_doc.reports_to_name)
			att_request.db_set("custom_l2_manager",emp_doc.l2_manager)
			att_request.db_set("custom_l2_mnager_name",emp_doc.l2_manager_name)
			frappe.db.commit()

		emp_abscon = frappe.db.exists('Employee Absconding', {'employee':emp_doc.employee})
		if emp_abscon:
			emp_absconding = frappe.get_doc("Employee Absconding",emp_abscon)
			emp_absconding.db_set("custom_l1_manager",emp_doc.l1_manager)
			emp_absconding.db_set("custom_l1_manager_name",emp_doc.reports_to_name)
			emp_absconding.db_set("custom_l2_manager",emp_doc.l2_manager)
			emp_absconding.db_set("custom_l2_manager_name",emp_doc.l2_manager_name)
			emp_absconding.db_set("custom_hr_manager",emp_doc.hr_manager)
			emp_absconding.db_set("custom_hr_manager_name",emp_doc.hr_manager_name)
			frappe.db.commit()

								

@frappe.whitelist()
def create_attendance_inactive_empployee():
	emp_list = frappe.get_all("Employee",filters={'status':'Inactive','resignation_letter_date':["between", ('2025-01-16', '2025-02-15')]})
	for j in emp_list:
		frappe.enqueue('vastu.vastu.scheduler.create_attendance',employee = j.name)



def create_attendance(employee):
	emp_chekin = frappe.get_all("Employee Checkin", filters={'employee':employee,'time':["between", ('2025-01-16', '2025-02-15')]})
	x =[]
	emp_doc = frappe.get_doc("Employee",employee)
	user_doc = frappe.get_doc("User",emp_doc.user_id)
	user_doc.db_set("enabled", 1)
	emp_doc.db_set("status",'Active')
	frappe.db.commit()
	for i in emp_chekin:
		emp_chekin_doc = frappe.get_doc("Employee Checkin",i.name)
		if emp_chekin_doc.time.date() not in x:
			if frappe.db.exists("Attendance",{'employee':emp_chekin_doc.employee,'attendance_date':emp_chekin_doc.time.date()}):
				pass
			else:
				attendance = frappe.new_doc("Attendance")
				attendance.employee = emp_chekin_doc.employee
				attendance.attendance_date = emp_chekin_doc.time
				attendance.status = "Present"
				attendance.save()
				attendance.submit()
				emp_chekin_doc.db_set("attendance",attendance.name)
				frappe.db.commit()
				x.append(emp_chekin_doc.time.date())

	emp_doc.db_set("status",'Inactive')
	user_doc.db_set("enabled", 0)
	frappe.db.commit()



# .................................................... For Confirmed ............................................
def create_leave_policy_assignment_for_confirmed():
	x = ['07838', '07758', '07613', '08451', '07022', '08366', '07092', '08015', '08648', '08593', '08547', '07288', '07385', '08485', '07713',
	 '08671', '08423', '08363', '08533', '06708', '07324', '06961', '06231', '05787', '08539', '08364', '03902', '08484', '07653', '08514', '08675',
	  '08554', '08573', '06778', '08373', '08540', '05709', '06891', '08678', '07858', '08443', '05986', '08609', '07574', '08516', '06005', '08160', 
	  '08501', '08652', '07916', '08161', '08437', '08686', '06073', '07038', '05143', '07247', '08541', '08461', '08333', '06271', '08548', '08518',
	   '08653', '07702', '08632', '07990', '05320', '08604', '08463', '08454', '08237', '06321', '06969', '08726', '07862', '07239', '07016', '08245', 
	   '08059', '08596', '08425', '08701', '10998', '07122', '08091', '07518', '08697', '08552', '07567', '07305', '08329', '07786', '08462', '08314', 
	   '07174', '08330', '07386', '08782', '07151', '08808', '06691', '07900', '06072', '08592', '08745', '07868', '08349', '06912', '07320', '07647', 
	   '07633', '06317', '08284', '07285', '05978', '07434', '08660', '07670', '08738', '08381', '06699', '08401', '08187', '08006', '08493', '07671', 
	   '08421', '07424', '06431', '06723', '08762', '08500', '04664', '08631', '05428', '07641', '08088', '08125', '08520', '07227', '07645', '08022', 
	   '06634', '06740', '08354', '07420', '08465', '08494', '08775', '08026', '07153', '07435', '06320', '08007', '07405', '07578', '07529', '07030', 
	   '08569', '07021', '08295', '07648', '08455', '08077', '08522', 'V1285', 'V1702', 'V2316', 'V2642', 'V2486', 'V2528', 'V2493', 'V2110', 'V2623', 
	   'V2550', 'V2491', 'V2518', 'V2589', 'V2524', 'V2191', 'V2558', 'V2548', 'V2546', 'V2431', 'V2406', 'V3754', 'V2513', 'V2495', 'V2580', 'V2222',
	    'V2541', 'V2268', 'V2515', 'V2397', 'V2029', 'V2085', 'V2563', 'V2453', 'V2490', 'V2077', 'V2368', 'V2502', 'V2164', 'V2339', 'V2345', 'V2503',
		'V2357', 'V2127', 'V2520', 'V2510', 'V2388', 'V2555', 'V2256', 'V2435', 'V2634', 'V1902', 'V2075', 'V2464', 'V1882', 'V2443', 'V1940', 'V2606', 
		'V2186', 'V1899', 'V2135', 'V2276', 'V2501', 'V1801', 'V2572', 'V2060', 'V1959', 'V1917', 'V2441', 'V2587', 'V2604', 'V1919', 'V2442', 'V1784', 
		'V2559', 'V1883', 'V2277']
	
	for i in x:
		leave_policy_assignment = frappe.db.exists("Leave Policy Assignment",{'employee':i,'leave_policy':'HR-LPOL-2024-00001','leave_period':'HR-LPR-2024-00003'})
		if not leave_policy_assignment:
			leave_policy_assign = frappe.new_doc("Leave Policy Assignment")	
			leave_policy_assign.employee = i
			leave_policy_assign.leave_policy = 'HR-LPOL-2024-00001'
			leave_policy_assign.carry_forward = 1
			leave_policy_assign.assignment_based_on = 'Leave Period'
			leave_policy_assign.leave_period = 'HR-LPR-2024-00003'
			leave_policy_assign.effective_from = '2025-01-01'
			leave_policy_assign.effective_to = '2025-12-31'
			leave_policy_assign.save()
			leave_policy_assign.submit()
			leave_allocaion = frappe.db.exists("Leave Allocation",{'employee':i,'leave_type':'Privilege Leave for Confirmed Employees','from_date':['between',('2025-01-01','2025-12-31')]})
			if leave_allocaion:
				leave_allocaion_doc = frappe.get_doc("Leave Allocation",leave_allocaion)
				leave_allocaion_doc.db_set("leave_policy_assignment",leave_policy_assign.name)
				leave_allocaion_doc.db_set("leave_policy",'HR-LPOL-2024-00001')
				leave_allocaion_doc.db_set("carry_forward",1)
				frappe.db.commit()



from hrms.hr.utils import get_earned_leaves, get_leave_allocations, get_monthly_earned_leave,create_additional_leave_ledger_entry
from frappe import _
from datetime import datetime
from frappe.utils import (
	add_days,
	cstr,
	flt,
	format_datetime,
	formatdate,
	get_datetime,
	get_first_day,
	get_last_day,
	get_link_to_form,
	get_number_format_info,
	getdate,
	nowdate,
)
def allocate_earned_leaves():
	"""Allocate earned leaves to Employees"""
	e_leave_types = get_earned_leaves()
	today = frappe.flags.current_date or getdate()

	for e_leave_type in e_leave_types:
		leave_allocations = get_leave_allocations(today, e_leave_type.name)
		for allocation in leave_allocations:
			if not allocation.leave_policy_assignment and not allocation.leave_policy:
				continue

			leave_policy = (
				allocation.leave_policy
				if allocation.leave_policy
				else frappe.db.get_value(
					"Leave Policy Assignment", allocation.leave_policy_assignment, ["leave_policy"]
				)
			)
			annual_allocation = frappe.db.get_value(
				"Leave Policy Detail",
				filters={"parent": leave_policy, "leave_type": e_leave_type.name},
				fieldname=["annual_allocation"],
			)
			date_of_joining = frappe.db.get_value("Employee", allocation.employee, "date_of_joining")

			from_date = allocation.from_date

			if e_leave_type.allocate_on_day == "Date of Joining":
				from_date = date_of_joining

			# if check_effective_date(
			# 	from_date, today, e_leave_type.earned_leave_frequency, e_leave_type.allocate_on_day
			# ):
				
			update_previous_leave_allocation(allocation, annual_allocation, e_leave_type, date_of_joining)


def update_previous_leave_allocation(allocation, annual_allocation, e_leave_type, date_of_joining):

	x = ['07838', '07758', '07613', '08451', '07022', '08366', '07092', '08015', '08648', '08593', '08547', '07288', '07385', '08485', '07713',
		'08671', '08423', '08363', '08533', '06708', '07324', '06961', '06231', '05787', '08539', '08364', '03902', '08484', '07653', '08514', '08675',
		'08554', '08573', '06778', '08373', '08540', '05709', '06891', '08678', '07858', '08443', '05986', '08609', '07574', '08516', '06005', '08160', 
		'08501', '08652', '07916', '08161', '08437', '08686', '06073', '07038', '05143', '07247', '08541', '08461', '08333', '06271', '08548', '08518',
		'08653', '07702', '08632', '07990', '05320', '08604', '08463', '08454', '08237', '06321', '06969', '08726', '07862', '07239', '07016', '08245', 
		'08059', '08596', '08425', '08701', '10998', '07122', '08091', '07518', '08697', '08552', '07567', '07305', '08329', '07786', '08462', '08314', 
		'07174', '08330', '07386', '08782', '07151', '08808', '06691', '07900', '06072', '08592', '08745', '07868', '08349', '06912', '07320', '07647', 
		'07633', '06317', '08284', '07285', '05978', '07434', '08660', '07670', '08738', '08381', '06699', '08401', '08187', '08006', '08493', '07671', 
		'08421', '07424', '06431', '06723', '08762', '08500', '04664', '08631', '05428', '07641', '08088', '08125', '08520', '07227', '07645', '08022', 
		'06634', '06740', '08354', '07420', '08465', '08494', '08775', '08026', '07153', '07435', '06320', '08007', '07405', '07578', '07529', '07030', 
		'08569', '07021', '08295', '07648', '08455', '08077', '08522', 'V1285', 'V1702', 'V2316', 'V2642', 'V2486', 'V2528', 'V2493', 'V2110', 'V2623', 
		'V2550', 'V2491', 'V2518', 'V2589', 'V2524', 'V2191', 'V2558', 'V2548', 'V2546', 'V2431', 'V2406', 'V3754', 'V2513', 'V2495', 'V2580', 'V2222',
		'V2541', 'V2268', 'V2515', 'V2397', 'V2029', 'V2085', 'V2563', 'V2453', 'V2490', 'V2077', 'V2368', 'V2502', 'V2164', 'V2339', 'V2345', 'V2503',
		'V2357', 'V2127', 'V2520', 'V2510', 'V2388', 'V2555', 'V2256', 'V2435', 'V2634', 'V1902', 'V2075', 'V2464', 'V1882', 'V2443', 'V1940', 'V2606', 
		'V2186', 'V1899', 'V2135', 'V2276', 'V2501', 'V1801', 'V2572', 'V2060', 'V1959', 'V1917', 'V2441', 'V2587', 'V2604', 'V1919', 'V2442', 'V1784', 
		'V2559', 'V1883', 'V2277']
	allocation = frappe.get_doc("Leave Allocation", allocation.name)
	if allocation.leave_type == 'Privilege Leave for Confirmed Employees' and allocation.employee in x:
		annual_allocation = flt(annual_allocation, allocation.precision("total_leaves_allocated"))

		# earned_leaves = get_monthly_earned_leave(
		# 	date_of_joining,
		# 	annual_allocation,
		# 	e_leave_type.earned_leave_frequency,
		# 	e_leave_type.rounding,
		# )
		create_date = allocation.creation
			
		# Check conditions and return the corresponding leave allocation
		if create_date < datetime(2025, 1, 1):
			earned_leaves = 7.5
		elif datetime(2024, 12, 31) < create_date < datetime(2025, 2, 1):
			earned_leaves = 5
		elif datetime(2025, 1, 31) < create_date < datetime(2025, 3, 1):
			earned_leaves = 2.5
		elif create_date > datetime(2025, 2, 28):
			earned_leaves = 0
			
		new_allocation = flt(allocation.total_leaves_allocated) + flt(earned_leaves)
		# new_allocation = 1 + flt(earned_leaves)
		new_allocation_without_cf = flt(
			flt(allocation.get_existing_leave_count()) + flt(earned_leaves),
			allocation.precision("total_leaves_allocated"),
		)

		if new_allocation > e_leave_type.max_leaves_allowed and e_leave_type.max_leaves_allowed > 0:
			new_allocation = e_leave_type.max_leaves_allowed

		if (
			new_allocation != allocation.total_leaves_allocated
			# annual allocation as per policy should not be exceeded
			and new_allocation_without_cf <= annual_allocation
		):
			today_date = frappe.flags.current_date or getdate()

			allocation.db_set("total_leaves_allocated", new_allocation, update_modified=True)

			create_additional_leave_ledger_entry(allocation, earned_leaves, today_date)

			if e_leave_type.allocate_on_day:
				text = _(
					"Allocated {0} leave(s) via scheduler on {1} based on the 'Allocate on Day' option set to {2}"
				).format(
					frappe.bold(earned_leaves), frappe.bold(formatdate(today_date)), e_leave_type.allocate_on_day
				)

			allocation.add_comment(comment_type="Info", text=text)





# .................................................... For Probation ............................................
@frappe.whitelist()
def create_leave_policy_assignment_for_probation():
	frappe.log_error("...1...","...2.....")
	y = ['11662', '11654', '11459', '11484', '11547', '11597', '11468', '11604', '11636', '11438', '11423', '11465', '11483', '11682', '11634', '11446', '11697', '11481', '11599', '11614', '11777', '11679', '11715', '11581', '11686', '11847', '11628', '11621', '11825', '11745', '11801', '11467', '11862', '11685', '11690', '11860', '11857', '11523', '11869', '11746', '11854', '11853', '11803', '11852', '11410', '11590', '11833', '11443', '11851', '11449', '11767', '11629', '11872', '11633', '11741', '11850', '11800', '11835', '11784', '11849', '11584', '11755', '11848', '11744', '11858', '11749', '11684', '11683', '11846', '11883', '11742', '11845', '11882', '11595', '11448', '11816', '11545', '11552', '11722', '11752', '11756', '11844', '11398', '11780', '11880', '11383', '11680', '11611', '11734', '11409', '11843', '11879', '11453', '11842', '11720', '11667', '11477', '11673', '11841', '11878', '11891', '11711', '11814', '11534', '11890', '11644', '11502', '11832', '11758', '11607', '11889', '11491', '11871', '11886', '11411', '11888', '11554', '11551', '11663', '11870', '11385', '11885', '11678', '11868', '11691', '11877', '11479', '11542', '11867', '11727', '11470', '11866', '11893', '11544', '11674', '11876', '11480', '11865', '11731', '11838', '11818', '11864', '11863', '11585', '11873', '11757', '11754', '11517', '11787', '11510', '11615', '11807', '11570', '11386', '11829', '11401', '11795', '11521', '11457', '11392', '11716', '11820', '11740', '11526', '11598', '11450', '11709', '11791', '11751', '11546', '11649', '11509', '11790', '11658', '11650', '11809', '11460', '11503', '11733', '11471', '11855', '11717', '11384', '11805', '11750', '11874', '11640', '11447', '11765', '11381', '11473', '11798', '11494', '11836', '11429', '11766', '11433', '11594', '11737', '11875', '11492', '11489', '11639', '11613', '11157', '11469', '11533', '11405', '11396', '11735', '11810', '11721', '11527', '11404', '11490', '11389', '11444', '11500', '11675', '11435', '11647', '11407', '11813', '11703', '11641', '11643', '11859', '11559', '11399', '11616', '11804', '11501', '11505', '11622', '11665', '11699', '11391', '11522', '11578', '11610', '11730', '11466', '11464', '11819', '11535', '11515', '11540', '11602', '11420', '11437', '11575', '11624', '11499', '11789', '11695', '11603', '11580', '11413', '11796', '11395', '11600', '11462', '11696', '11441', '11768', '11431', '11573', '11783', '11567', '11588', '11700', '11668', '11454', '11524', '11708', '11785', '11793', '11557', '11419', '11440', '11596', '11677', '11601', '11442', '11828', '11769', '11532', '11474', '11417', '11797', '11486', '11493', '11558', '11608', '11712', '11591', '11511', '11747', '11635', '11609', '11617', '11653', '11400', '11561', '11664', '11458', '11773', '11806', '11487', '11605', '11626', '11724', '11786', '11606', '11586', '11625', '11811', '11666', '11713', '11562', '11402', '11548', '11563', '11538', '11416', '11726', '11461', '11506', '11632', '11774', '11812', '11637', '11823', '11763', '11539', '11566', '11428', '11824', '11507', '11418', '11571', '11728', '11692', '11815', '11485', '11421', '11723', '11778', '11569', '11432', '11642', '11579', '11518', '08617', '11631', '11382', '11788', '11645', '11729', '11714', '11719', '11528', '11827', '11393', '11572', '11463', '11693', '11748', '11387', '11781', '11560', '11736', '11661', '11660', '11646', '11856', '11831', '11762', '11541', '11822', '11732', '11529', '11427', '11577', '11652', '11834', '11894', '11694', '11895', '11896', '11897', '11779', '11516', '11898', '11794', '11426', '11901', '11397', '11659', '11902', '11903', '11576', '11904', '11905', '11430', '11906', '11907', '11530', '11476', '11656', '11908', '11909', '11910', '11911', '11912', '11536', '11582', '11913', '11914', '11915', '11839', '11718', '11916', '11406', '11669', '11689', '11698', '11403', '11592', '11670', '11408', '11775', '11620', '11738', '11651', '11390', '11830', '08681', '11826', '11761', '11537', '11739', '11564', '11671', '11702', '11776', '11672', '11414', '11422', '11619', '11574', '11525', '11583', '11439', '11549', '11705', '11861', '11770', '11808', '11676', '11782', '11553', '11475', '11706', '11760', '11627', '11681', '11764', '11587', '11436', '11802', '11837', '11388', '11482', '11725', '11707', '11688', '11593', '11771', '11900', '11899', '11817', '11759', '11887', '11881', '11884', '11840', '11498', '11743', '11655', '11648', '11555', '11821', '11657', '11451', '11369', '11753', '11772', '11504', '11892', '11531', '11513', '11792', '11799', '11394', '11424', '11434', '11514', '11630', '11623', '11520', '11456', '08524', 'V3773', 'V3663', 'V3753', 'V3707', 'V3687', 'V3669', 'V3784', 'V3783', 'V3782', 'V3781', 'V3676', 'V3778', 'V3776', 'V3709', 'V3708', 'V3774', 'V3672', 'V3771', 'V3666', 'V3639', 'V3704', 'V3775', 'V3720', 'V3654', 'V3758', 'V3785', 'V3772', 'V3681', 'V3724', 'V3739', 'V3688', 'V3703', 'V3679', 'V3714', 'V3734', 'V3752', 'V3698', 'V3642', 'V3731', 'V3678', 'V3668', 'V3755', 'V3644', 'V3719', 'V3662', 'V3693', 'V3638', 'V3659', 'V3674', 'V3763', 'V3750', 'V3651', 'V3697', 'V3745', 'V3702', 'V3634', 'V3723', 'V3652', 'V3641', 'V3647', 'V3682', 'V3769', 'V3717', 'V3711', 'V3691', 'V3637', 'V3765', 'V3780', 'V3645', 'V3635', 'V3675', 'V3660', 'V3757', 'V3729', 'V3658', 'V3699', 'V3741', 'V3747', 'V3779', 'V3749', 'V3762', 'V3727', 'V3690', 'V3653', 'V3768', 'V3650', 'V3738', 'V3770', 'V3640', 'V3689', 'V3761', 'V3636', 'V3685', 'V3673', 'V3661', 'V3705', 'V3683', 'V3748', 'V3648', 'V3732', 'V3744', 'V3710', 'V3713', 'V3767', 'V3746', 'V3667', 'V3686', 'V3665', 'V3722', 'V3715', 'V3730', 'V3725', 'V3759', 'V3646', 'V3671', 'V3737', 'V3742', 'V3694', 'V3766', 'V3760', 'V3712', 'V3728', 'V3726', 'V3692', 'V3764', 'V3777', 'V3680', 'V3786', 'V3756', 'V3787', 'V3790', 'V3791', 'V3792', 'V3793', 'V3794', 'V3735', 'V3795', 'V3796', 'V3798', 'V3799', 'V3800', 'V3801', 'V3802', 'V3803', 'V3804', 'V3805', 'V3657', 'V3649', 'V3751', 'V3716', 'V3788', 'V3740', 'V3733', 'V3736', 'V3797', 'V3789', 'V3700', 'V3721', 'V3643', 'V3743', 'V3696', 'V3664', 'V3718', 'V3706']
	for i in y:

		emp_doc_date_joining = frappe.get_value("Employee",i,'date_of_joining')
		first_day_next_month = next_month_first_date(emp_doc_date_joining)

		leave_policy_assignment = frappe.db.exists("Leave Policy Assignment",{'employee':i,'leave_policy':'HR-LPOL-2024-00002','leave_period':'HR-LPR-2024-00003'})
		if not leave_policy_assignment:
			leave_policy_assign = frappe.new_doc("Leave Policy Assignment")	
			leave_policy_assign.employee = i
			leave_policy_assign.leave_policy = 'HR-LPOL-2024-00002'
			leave_policy_assign.carry_forward = 1
			leave_policy_assign.assignment_based_on = 'Leave Period'
			leave_policy_assign.leave_period = 'HR-LPR-2024-00003'
			leave_policy_assign.effective_from = '2025-01-01'
			leave_policy_assign.effective_to = '2025-12-31'
			leave_policy_assign.save()
			leave_policy_assign.submit()
			leave_allocaion = frappe.db.exists("Leave Allocation",{'employee':i,'leave_type':'Privilege Leave for Employees on Probation','from_date':['between',('2025-01-01','2025-12-31')]})
			if leave_allocaion:
				leave_allocaion_doc = frappe.get_doc("Leave Allocation",leave_allocaion)
				leave_allocaion_doc.db_set("leave_policy_assignment",leave_policy_assign.name)
				leave_allocaion_doc.db_set("leave_policy",'HR-LPOL-2024-00002')
				leave_allocaion_doc.db_set("carry_forward",1)
				frappe.db.commit()
			else:
				new_leave_allocation = frappe.new_doc("Leave Allocation")
				new_leave_allocation.employee = i
				new_leave_allocation.leave_type = "Privilege Leave for Employees on Probation"
				new_leave_allocation.new_leaves_allocated = 0
				new_leave_allocation.from_date = first_day_next_month
				new_leave_allocation.to_date = '2025-12-31'
				new_leave_allocation.leave_policy_assignment = leave_policy_assign.name
				new_leave_allocation.leave_policy = 'HR-LPOL-2024-00002'
				new_leave_allocation.carry_forward =1
				new_leave_allocation.save()
				new_leave_allocation.submit()
				frappe.log_error("...3...","...4.....")



def next_month_first_date(input_date):
	# Convert input string to a datetime object if it's a string
	if isinstance(input_date, str):
		input_date = datetime.strptime(input_date, "%Y-%m-%d")
	
	# Calculate next month
	if input_date.month == 12:
		next_month = 1
		year = input_date.year + 1
	else:
		next_month = input_date.month + 1
		year = input_date.year
	
	# The first date of the next month
	first_day_of_next_month = datetime(year, next_month, 1)
	return first_day_of_next_month




from hrms.hr.utils import get_earned_leaves, get_leave_allocations, get_monthly_earned_leave,create_additional_leave_ledger_entry
from frappe import _
from datetime import datetime
from frappe.utils import (
	add_days,
	cstr,
	flt,
	format_datetime,
	formatdate,
	get_datetime,
	get_first_day,
	get_last_day,
	get_link_to_form,
	get_number_format_info,
	getdate,
	nowdate,
)
def allocate_earned_leaves_1():
	"""Allocate earned leaves to Employees"""
	e_leave_types = get_earned_leaves()
	today = frappe.flags.current_date or getdate()

	for e_leave_type in e_leave_types:
		leave_allocations = get_leave_allocations(today, e_leave_type.name)
		for allocation in leave_allocations:
			if not allocation.leave_policy_assignment and not allocation.leave_policy:
				continue

			leave_policy = (
				allocation.leave_policy
				if allocation.leave_policy
				else frappe.db.get_value(
					"Leave Policy Assignment", allocation.leave_policy_assignment, ["leave_policy"]
				)
			)
			annual_allocation = frappe.db.get_value(
				"Leave Policy Detail",
				filters={"parent": leave_policy, "leave_type": e_leave_type.name},
				fieldname=["annual_allocation"],
			)
			date_of_joining = frappe.db.get_value("Employee", allocation.employee, "date_of_joining")

			from_date = allocation.from_date

			if e_leave_type.allocate_on_day == "Date of Joining":
				from_date = date_of_joining

			# if check_effective_date(
			# 	from_date, today, e_leave_type.earned_leave_frequency, e_leave_type.allocate_on_day
			# ):
				
			update_previous_leave_allocation_1(allocation, annual_allocation, e_leave_type, date_of_joining)


def update_previous_leave_allocation_1(allocation, annual_allocation, e_leave_type, date_of_joining):

	y = ['11662', '11654', '11459', '11484', '11547', '11597', '11468', '11604', '11636', '11438', '11423', '11465', '11483', '11682', '11634', '11446', '11697', '11481', '11599', '11614', '11777', '11679', '11715', '11581', '11686', '11847', '11628', '11621', '11825', '11745', '11801', '11467', '11862', '11685', '11690', '11860', '11857', '11523', '11869', '11746', '11854', '11853', '11803', '11852', '11410', '11590', '11833', '11443', '11851', '11449', '11767', '11629', '11872', '11633', '11741', '11850', '11800', '11835', '11784', '11849', '11584', '11755', '11848', '11744', '11858', '11749', '11684', '11683', '11846', '11883', '11742', '11845', '11882', '11595', '11448', '11816', '11545', '11552', '11722', '11752', '11756', '11844', '11398', '11780', '11880', '11383', '11680', '11611', '11734', '11409', '11843', '11879', '11453', '11842', '11720', '11667', '11477', '11673', '11841', '11878', '11891', '11711', '11814', '11534', '11890', '11644', '11502', '11832', '11758', '11607', '11889', '11491', '11871', '11886', '11411', '11888', '11554', '11551', '11663', '11870', '11385', '11885', '11678', '11868', '11691', '11877', '11479', '11542', '11867', '11727', '11470', '11866', '11893', '11544', '11674', '11876', '11480', '11865', '11731', '11838', '11818', '11864', '11863', '11585', '11873', '11757', '11754', '11517', '11787', '11510', '11615', '11807', '11570', '11386', '11829', '11401', '11795', '11521', '11457', '11392', '11716', '11820', '11740', '11526', '11598', '11450', '11709', '11791', '11751', '11546', '11649', '11509', '11790', '11658', '11650', '11809', '11460', '11503', '11733', '11471', '11855', '11717', '11384', '11805', '11750', '11874', '11640', '11447', '11765', '11381', '11473', '11798', '11494', '11836', '11429', '11766', '11433', '11594', '11737', '11875', '11492', '11489', '11639', '11613', '11157', '11469', '11533', '11405', '11396', '11735', '11810', '11721', '11527', '11404', '11490', '11389', '11444', '11500', '11675', '11435', '11647', '11407', '11813', '11703', '11641', '11643', '11859', '11559', '11399', '11616', '11804', '11501', '11505', '11622', '11665', '11699', '11391', '11522', '11578', '11610', '11730', '11466', '11464', '11819', '11535', '11515', '11540', '11602', '11420', '11437', '11575', '11624', '11499', '11789', '11695', '11603', '11580', '11413', '11796', '11395', '11600', '11462', '11696', '11441', '11768', '11431', '11573', '11783', '11567', '11588', '11700', '11668', '11454', '11524', '11708', '11785', '11793', '11557', '11419', '11440', '11596', '11677', '11601', '11442', '11828', '11769', '11532', '11474', '11417', '11797', '11486', '11493', '11558', '11608', '11712', '11591', '11511', '11747', '11635', '11609', '11617', '11653', '11400', '11561', '11664', '11458', '11773', '11806', '11487', '11605', '11626', '11724', '11786', '11606', '11586', '11625', '11811', '11666', '11713', '11562', '11402', '11548', '11563', '11538', '11416', '11726', '11461', '11506', '11632', '11774', '11812', '11637', '11823', '11763', '11539', '11566', '11428', '11824', '11507', '11418', '11571', '11728', '11692', '11815', '11485', '11421', '11723', '11778', '11569', '11432', '11642', '11579', '11518', '08617', '11631', '11382', '11788', '11645', '11729', '11714', '11719', '11528', '11827', '11393', '11572', '11463', '11693', '11748', '11387', '11781', '11560', '11736', '11661', '11660', '11646', '11856', '11831', '11762', '11541', '11822', '11732', '11529', '11427', '11577', '11652', '11834', '11894', '11694', '11895', '11896', '11897', '11779', '11516', '11898', '11794', '11426', '11901', '11397', '11659', '11902', '11903', '11576', '11904', '11905', '11430', '11906', '11907', '11530', '11476', '11656', '11908', '11909', '11910', '11911', '11912', '11536', '11582', '11913', '11914', '11915', '11839', '11718', '11916', '11406', '11669', '11689', '11698', '11403', '11592', '11670', '11408', '11775', '11620', '11738', '11651', '11390', '11830', '08681', '11826', '11761', '11537', '11739', '11564', '11671', '11702', '11776', '11672', '11414', '11422', '11619', '11574', '11525', '11583', '11439', '11549', '11705', '11861', '11770', '11808', '11676', '11782', '11553', '11475', '11706', '11760', '11627', '11681', '11764', '11587', '11436', '11802', '11837', '11388', '11482', '11725', '11707', '11688', '11593', '11771', '11900', '11899', '11817', '11759', '11887', '11881', '11884', '11840', '11498', '11743', '11655', '11648', '11555', '11821', '11657', '11451', '11369', '11753', '11772', '11504', '11892', '11531', '11513', '11792', '11799', '11394', '11424', '11434', '11514', '11630', '11623', '11520', '11456', '08524', 'V3773', 'V3663', 'V3753', 'V3707', 'V3687', 'V3669', 'V3784', 'V3783', 'V3782', 'V3781', 'V3676', 'V3778', 'V3776', 'V3709', 'V3708', 'V3774', 'V3672', 'V3771', 'V3666', 'V3639', 'V3704', 'V3775', 'V3720', 'V3654', 'V3758', 'V3785', 'V3772', 'V3681', 'V3724', 'V3739', 'V3688', 'V3703', 'V3679', 'V3714', 'V3734', 'V3752', 'V3698', 'V3642', 'V3731', 'V3678', 'V3668', 'V3755', 'V3644', 'V3719', 'V3662', 'V3693', 'V3638', 'V3659', 'V3674', 'V3763', 'V3750', 'V3651', 'V3697', 'V3745', 'V3702', 'V3634', 'V3723', 'V3652', 'V3641', 'V3647', 'V3682', 'V3769', 'V3717', 'V3711', 'V3691', 'V3637', 'V3765', 'V3780', 'V3645', 'V3635', 'V3675', 'V3660', 'V3757', 'V3729', 'V3658', 'V3699', 'V3741', 'V3747', 'V3779', 'V3749', 'V3762', 'V3727', 'V3690', 'V3653', 'V3768', 'V3650', 'V3738', 'V3770', 'V3640', 'V3689', 'V3761', 'V3636', 'V3685', 'V3673', 'V3661', 'V3705', 'V3683', 'V3748', 'V3648', 'V3732', 'V3744', 'V3710', 'V3713', 'V3767', 'V3746', 'V3667', 'V3686', 'V3665', 'V3722', 'V3715', 'V3730', 'V3725', 'V3759', 'V3646', 'V3671', 'V3737', 'V3742', 'V3694', 'V3766', 'V3760', 'V3712', 'V3728', 'V3726', 'V3692', 'V3764', 'V3777', 'V3680', 'V3786', 'V3756', 'V3787', 'V3790', 'V3791', 'V3792', 'V3793', 'V3794', 'V3735', 'V3795', 'V3796', 'V3798', 'V3799', 'V3800', 'V3801', 'V3802', 'V3803', 'V3804', 'V3805', 'V3657', 'V3649', 'V3751', 'V3716', 'V3788', 'V3740', 'V3733', 'V3736', 'V3797', 'V3789', 'V3700', 'V3721', 'V3643', 'V3743', 'V3696', 'V3664', 'V3718', 'V3706']
	
	allocation = frappe.get_doc("Leave Allocation", allocation.name)
	if allocation.leave_type == 'Privilege Leave for Employees on Probation' and allocation.employee in y:
		annual_allocation = flt(annual_allocation, allocation.precision("total_leaves_allocated"))

		# earned_leaves = get_monthly_earned_leave(
		# 	date_of_joining,
		# 	annual_allocation,
		# 	e_leave_type.earned_leave_frequency,
		# 	e_leave_type.rounding,
		# )

		date_joining = frappe.get_value("Employee",allocation.employee,'date_of_joining')

		# Check conditions and return the corresponding leave allocation
		if date_joining < datetime(2025, 1, 1).date():
			earned_leaves = 3
		elif datetime(2024, 12, 31).date() < date_joining < datetime(2025, 2, 1).date():
			earned_leaves = 2
		elif datetime(2025, 1, 31).date() < date_joining < datetime(2025, 3, 1).date():
			earned_leaves = 1
		elif date_joining > datetime(2025, 2, 28).date():
			earned_leaves = 0
			
		leave_ledger_list = frappe.get_all("Leave Ledger Entry", filters={'transaction_name': allocation.name, 'from_date':['between',('2025-01-01','2025-12-31')] })
		if len(leave_ledger_list) > 0:
			leave_ledger_doc= frappe.get_doc("Leave Ledger Entry", leave_ledger_list[0].name)
			earned_leaves = earned_leaves - leave_ledger_doc.leaves
		new_allocation = flt(allocation.total_leaves_allocated) + flt(earned_leaves)
		
		# new_allocation = 1 + flt(earned_leaves)
		new_allocation_without_cf = flt(
			flt(allocation.get_existing_leave_count()) + flt(earned_leaves),
			allocation.precision("total_leaves_allocated"),
		)

		if new_allocation > e_leave_type.max_leaves_allowed and e_leave_type.max_leaves_allowed > 0:
			new_allocation = e_leave_type.max_leaves_allowed

		if (
			new_allocation != allocation.total_leaves_allocated
			# annual allocation as per policy should not be exceeded
			and new_allocation_without_cf <= annual_allocation
		):
			today_date = frappe.flags.current_date or getdate()

			allocation.db_set("total_leaves_allocated", new_allocation, update_modified=True)

			create_additional_leave_ledger_entry(allocation, earned_leaves, today_date)

			if e_leave_type.allocate_on_day:
				text = _(
					"Allocated {0} leave(s) via scheduler on {1} based on the 'Allocate on Day' option set to {2}"
				).format(
					frappe.bold(earned_leaves), frappe.bold(formatdate(today_date)), e_leave_type.allocate_on_day
				)

			allocation.add_comment(comment_type="Info", text=text)



# .............................................. Set final confirmtion date in Employee Confirmation ........................................
@frappe.whitelist()
def update_confimation_date():
	emp_confim_list = frappe.get_all("Employee Confirmation", filters={'workflow_state':'Submitted'})
	for i in emp_confim_list:
		emp_confim_doc = frappe.get_doc("Employee Confirmation", i.name)

		expected_date = datetime.strptime('2025-01-01', "%Y-%m-%d").date()
		x = emp_confim_doc.modified.date()
		previous_date = x - timedelta(days=1)
		if emp_confim_doc.modified.date() > expected_date:
			if emp_confim_doc.final_confirmation_date == emp_confim_doc.modified.date():
				pass
			else:
				emp_confim_doc.db_set("final_confirmation_date",x)
				emp_doc = frappe.get_doc("Employee",emp_confim_doc.employee)
				emp_doc.db_set("final_confirmation_date",x)
				frappe.db.commit()
				
				exists_leave_policy_assign = frappe.db.exists("Leave Policy Assignment",{'employee':emp_confim_doc.employee,'leave_policy':'HR-LPOL-2024-00001','leave_period':'HR-LPR-2024-00003'})
				if not exists_leave_policy_assign:
					leave_period_Doc = frappe.get_doc("Leave Period", "HR-LPR-2024-00003")
					leave_policy_assign = frappe.new_doc("Leave Policy Assignment")	
					leave_policy_assign.employee = emp_confim_doc.employee
					leave_policy_assign.leave_policy = 'HR-LPOL-2024-00001'
					leave_policy_assign.carry_forward = 1
					leave_policy_assign.assignment_based_on = 'Leave Period'
					leave_policy_assign.leave_period = leave_period_Doc.name
					leave_policy_assign.effective_from = leave_period_Doc.from_date
					leave_policy_assign.effective_to = leave_period_Doc.to_date
					leave_policy_assign.save()
					leave_policy_assign.submit()
					leave_allocaion = frappe.db.exists("Leave Allocation",{'employee':emp_confim_doc.employee,'leave_type':'Privilege Leave for Confirmed Employees','from_date':['between',('2025-01-01','2025-12-31')]})
					if leave_allocaion:
						leave_allocaion_doc = frappe.get_doc("Leave Allocation",leave_allocaion)
						leave_allocaion_doc.db_set("leave_policy_assignment",leave_policy_assign.name)
						leave_allocaion_doc.db_set("leave_policy",'HR-LPOL-2024-00001')
						leave_allocaion_doc.db_set("carry_forward",1)
						leave_allocaion_doc.db_set("from_date", x)
						frappe.db.commit()

					leave_allocation_p = frappe.get_all("Leave Allocation", filters= {'employee': emp_confim_doc.employee, 'leave_type': 'Privilege Leave for Employees on Probation'},order_by='creation desc', limit = 1)
					if leave_allocation_p:
						for j in leave_allocation_p:
							leavea_app_docs = frappe.get_doc("Leave Allocation" , j.name)
							frappe.db.set_value("Leave Allocation", j.name, "to_date", previous_date)
					

				else:
					leave_allocation_p = frappe.get_all("Leave Allocation", filters= {'employee': emp_confim_doc.employee, 'leave_type': 'Privilege Leave for Employees on Probation'},order_by='creation desc', limit = 1)
					if leave_allocation_p:
						for j in leave_allocation_p:
							leavea_app_docs = frappe.get_doc("Leave Allocation" , j.name)
							frappe.db.set_value("Leave Allocation", j.name, "to_date", previous_date)

					leave_application_c = frappe.get_all("Leave Allocation", filters={'employee':emp_confim_doc.employee , 'leave_type': 'Privilege Leave for Confirmed Employees'})
					if leave_application_c:
						for j in leave_application_c:
							leavea_app_docs = frappe.get_doc("Leave Allocation" , j.name)
							frappe.db.set_value("Leave Allocation", j.name, "from_date", x)


#..................................................... Set user Permission for HR manager based on State ...........................
@frappe.whitelist()
def set_user_permission_for_state():
	frappe.enqueue(method="vastu.vastu.scheduler.enqueue_set_user_permission_for_state",queue='long',timeout=30000,is_async=True)

@frappe.whitelist()
def enqueue_set_user_permission_for_state():
	emp_doc_list = frappe.db.sql("""Select name from `tabEmployee` where status in ('Active','Resigned')""",as_dict=1)
	for i in emp_doc_list:
		emp_doc = frappe.get_doc("Employee",i.name)
		ignore_permissions= True
		if emp_doc.hr_manager:
			state_user_permission_exists = frappe.db.exists("User Permission", {"allow": "State", "for_value": emp_doc.state, "user": emp_doc.hr_manager})
			if not state_user_permission_exists:
				doc = frappe.get_doc(
					dict(
						doctype="User Permission",
						user = emp_doc.hr_manager,
						allow = "State",
						for_value = emp_doc.state,
						is_default=0,
						applicable_for=None,
						apply_to_all_doctypes=1,
						hide_descendants=0,
					)).insert(ignore_permissions=ignore_permissions)
				print("...................2......................")


#..................................................... Set HR manager details based on State in Employee...........................
@frappe.whitelist()
def set_hr_manager_from_state():
	frappe.enqueue(method="vastu.vastu.scheduler.enqueue_set_hr_manager_from_state",queue='long',timeout=30000,is_async=True)

@frappe.whitelist()
def enqueue_set_hr_manager_from_state():
	emp_doc_list = frappe.db.sql("""Select name from `tabEmployee` where status in ('Active','Resigned') """,as_dict=1)
	for i in emp_doc_list:
		emp_doc = frappe.get_doc("Employee",i.name)
		state_doc = frappe.get_doc("State", emp_doc.state)
		for j in state_doc.entity_manager:
			emp_doc.db_set("hr_manager", j.company_email)
			emp_doc.db_set("hr_manager_name" , j.manager_name)
			emp_doc.db_set("custom_hr_manager_code" , j.manager)
			frappe.db.commit()



#..................................................... Set Entity manager Child Table  based on State in Branch ...........................
@frappe.whitelist()
def set_hr_manager_in_state():
	frappe.enqueue(method="vastu.vastu.scheduler.enqueue_set_hr_manager_in_state",queue='long',timeout=30000,is_async=True)

@frappe.whitelist()
def enqueue_set_hr_manager_in_state():
	print("3333333333333333333333333")
	# branch_doc_list = frappe.db.sql("""Select name from `tabBranch` where status ='Active' """,as_dict=1)
	branch_doc_list = ['0027','0187','0058','0175','0155','0118','0172','0053','0056','0082','0092','0098','0174',
						'0128','0126','0063','0055','0062','0066','0069','0079','0081','0084','0096','0111',
						'0177','0212','0030','0115','0122','0135','0169','0011','0190','0094','0051','0195',
						'0018','0165','0181','0059','0067','0086','0057','0105','0147','0113','0074','0160',
						'0161','0090','0045','0104','0004']
	for i in branch_doc_list:
		branch_doc = frappe.get_doc("Branch",i)
		branch_doc.set("custom_entity_manager", [])
		state_doc = frappe.get_doc("State", branch_doc.state)

		for rec in state_doc.entity_manager:
			branch_doc.append("custom_entity_manager", {
				"company_email": rec.company_email,
				"manager_name": rec.manager_name,
				"manager": rec.manager,
			})
		branch_doc.save()

#.......................................................Set only 5 Leave Balance in Confimed Leave allocation creation date > 01-03-2025.......................................
# @frappe.whitelist()
# def set_leave_for_leave_allocation():
# 	leave_allocation_list = frappe.get_all("Leave Allocation",filters={'employee':'05896','leave_type':'Privilege Leave for Confirmed Employees','creation':['>','2025-03-31'],'new_leaves_allocated':['=',5],'total_leaves_allocated':['=',5]})
# 	for i in leave_allocation_list:
# 		leave_allocation = frappe.get_doc("Leave Allocation",i.name)
# 		print("...........................",leave_allocation)
# 		leave_allocation_probation = frappe.get_all("Leave Allocation", filters= {'employee': leave_allocation.employee, 'leave_type': 'Privilege Leave for Employees on Probation'},order_by='creation desc', limit = 1)
# 		for j in leave_allocation_probation:
# 			leave_allocation_p = frappe.get_doc("Leave Allocation",j.name)
# 			print("..............",leave_allocation_p)

		
		# new_leave = leave_allocation.new_leaves_allocated - 5
		# total_leave = leave_allocation.total_leaves_allocated - new_leave
		# leave_allocation.db_set("new_leaves_allocated",5)
		# leave_allocation.db_set("total_leaves_allocated",total_leave)
		# frappe.db.commit()

		# leave_ledger_entry_list = frappe.get_all("Leave Ledger Entry",filters={'employee':leave_allocation.employee,'leave_type':'Privilege Leave for Confirmed Employees','transaction_name':leave_allocation.name})
		# for i in leave_ledger_entry_list:
		# 	leave_ledger_entry = frappe.get_doc("Leave Ledger Entry",i.name)
		# 	leave_ledger_entry.db_set("leaves",5)
		# 	frappe.db.commit()

#-----------------------------Carry forword leave balance for confirmed emplpoyee--------------

@frappe.whitelist()
def set_leave_allocation():
	 
	leave_allocation_list = frappe.get_all("Leave Allocation",filters={'leave_type':'Privilege Leave for Confirmed Employees','creation':['>','2025-04-01'],'new_leaves_allocated':['=',5],'total_leaves_allocated':['=',5]})
	for i in leave_allocation_list:
		leave_allocation = frappe.get_doc("Leave Allocation",i.name)
		leave_allocation_probation = frappe.get_all("Leave Allocation", filters= {'employee': leave_allocation.employee, 'leave_type': 'Privilege Leave for Employees on Probation'},order_by='creation desc', limit = 1)
		for j in leave_allocation_probation:
			leave_allocation_p = frappe.get_doc("Leave Allocation",j.name)
				

		total_leave = leave_allocation_p.total_leaves_allocated
		
		leave_allocation.db_set("new_leaves_allocated",total_leave)
		leave_allocation.db_set("total_leaves_allocated",total_leave)
		frappe.db.commit()
		 
		leave_ledger_entry_list = frappe.get_all("Leave Ledger Entry",filters={'employee':leave_allocation.employee,'leave_type':'Privilege Leave for Confirmed Employees','transaction_name':leave_allocation.name})
		for i in leave_ledger_entry_list:
			leave_ledger_entry = frappe.get_doc("Leave Ledger Entry",i.name)
			leave_ledger_entry.db_set("leaves",leave_allocation.total_leaves_allocated)
			frappe.db.commit()
			 

 
@frappe.whitelist()
def update_inactive_emp():
	inactive_emp_list = frappe.get_all("Employee", filters={"status": "Inactive", "relieving_date": [">", "2025-01-01"]})
	print(inactive_emp_list)

	for m in inactive_emp_list:
		leave_allocation = frappe.get_all("Leave Allocation", filters={"employee": m.name},fields=["name", "employee"])
		
		if leave_allocation:
			for k in leave_allocation:
				leave_ledger_entry_list = frappe.get_all("Leave Ledger Entry",filters={'employee':k.employee,'transaction_name':k.name})
				for l in leave_ledger_entry_list:
					ledger_entry_doc = frappe.get_doc("Leave Ledger Entry", l.name)
					ledger_entry_doc.db_set("is_expired",1)
				

	frappe.db.commit()

#Set user permission to entity manager
@frappe.whitelist()
def set_user_permission_for_entity_manager():
	frappe.enqueue(method="vastu.vastu.scheduler.enqueue_set_user_permission_for_entity_manager",queue='long',timeout=30000,is_async=True)

@frappe.whitelist()
def enqueue_set_user_permission_for_entity_manager():
	ignore_permissions = True
	try:
		state = frappe.db.sql("""SELECT name, state FROM `tabBranch` WHERE status = 'Active'""", as_dict=1)
		
		for i in state:
			state_doc = frappe.get_doc("State", i.state)
			branch_doc = frappe.get_doc("Branch", i.name)
			for m in state_doc.entity_manager:
				for k in branch_doc.custom_entity_manager:
					k.manager = m.manager
					k.manager_name = m.manager_name
					k.company_email = m.company_email
					k.mobile = m.mobile
				
			branch_doc.save(ignore_permissions=ignore_permissions)

			if branch_doc.custom_entity_manager:
				for k in branch_doc.custom_entity_manager:
					entity_user_permission_exists = frappe.db.exists(
						"User Permission", 
						{"allow": "Branch", "for_value": branch_doc.name, "user": k.company_email}
					)
					if not entity_user_permission_exists:
						doc = frappe.get_doc(
							dict(
								doctype="User Permission",
								user=k.company_email,
								allow="Branch",
								for_value=branch_doc.name,
								is_default=0,
								applicable_for=None,
								apply_to_all_doctypes=1,
								hide_descendants=0,
							)
						).insert(ignore_permissions=ignore_permissions)
						print("...................2......................")
	except Exception as e:
		frappe.log_error(f"Error in enqueue_set_user_permission_for_entity_manager: {str(e)}")
		print(f"Error: {e}")


from frappe.utils import nowdate

@frappe.whitelist()
def custom_birthday_wishes():
	today = datetime.strptime(nowdate(), "%Y-%m-%d")
	day = today.day
	month = today.month

	employees = frappe.db.sql("""
		SELECT company_email, name_as_per_aadhar, department, l1_manager, l2_manager, hr_manager, exit_manager
		FROM `tabEmployee`
		WHERE status IN ("Active", "Resigned")
		AND DAY(date_of_birth) = %s
		AND MONTH(date_of_birth) = %s
	""", (day, month), as_dict=True)

	for emp in employees:
		if emp.company_email:
			subject = f"Happy Birthday - {emp.name_as_per_aadhar} 🎉"
			message = f"""
				Dear {emp.name_as_per_aadhar},<br><br>
				Wishing you a very happy birthday on behalf of the Vastu team! Your dedication to the <b>{emp.department}</b> team is truly appreciated.<br>
				May this year bring you continued success, good health, and happiness.<br><br>
				Best Wishes,<br>
				Team HR
			"""
			cc_list = [email for email in [emp.l1_manager, emp.l2_manager, emp.hr_manager, emp.exit_manager] if email]
			frappe.sendmail(
				sender="hr.notifications@vastuhfc.com",
				recipients=[emp.company_email],
				cc=cc_list,
				subject=subject,
				message=message,
				expose_recipients="header",
				now=True,
			)

# def enqueue_birthday_wishes():
# 	frappe.enqueue(method="vastu.vastu.scheduler.custom_birthday_wishes",queue='long', timeout=6000 ,is_async=True)

def custom_anniversary_wishes():
	today = datetime.strptime(nowdate(), "%Y-%m-%d")
	day = today.day
	month = today.month

	employees = frappe.db.sql("""
		SELECT company_email, name_as_per_aadhar, department, l1_manager, l2_manager, hr_manager, exit_manager
		FROM `tabEmployee`
		WHERE status IN ("Active", "Resigned")
		AND DAY(date_of_joining) = %s
		AND MONTH(date_of_joining) = %s
	""", (day, month), as_dict=True)

	for emp in employees:
		if emp.company_email:
			subject = f"Happy Work Anniversary - {emp.name_as_per_aadhar}"

			message = f"""
			Dear {emp.name_as_per_aadhar},<br>
			<br>

			Congratulations on completing another year with Vastu! On behalf of the entire team, we sincerely appreciate your continued dedication and contributions to the <b>{emp.department}</b> team.<br>

			Wishing you many more successful years ahead, filled with growth, learning, and achievements.<br>
			<br>

			Regards,<br>
			Team HR
			"""
			cc_list = [email for email in [emp.l1_manager, emp.l2_manager, emp.hr_manager, emp.exit_manager] if email]

			frappe.sendmail(
				sender="hr.notifications@vastuhfc.com",
				# sender = "saumyaranjan.pati@vastuhfc.com",
				recipients=[emp.company_email],
				cc=cc_list,
				subject=subject,
				message=message,
				expose_recipients="header",
				now=True
			)

# def enqueue_anniversary_wishes():
#     frappe.enqueue("vastu.vastu.scheduler.anniversary_wishes", queue="default", job_name="anniversary_wishes")


def allocate_bereavement_leave():
    leave_type = "Bereavement Leave"
    allocation_days = 5
    today = getdate(nowdate())
    current_year = today.year

    if not frappe.db.exists("Leave Type", leave_type):
        frappe.log_error("Bereavement Leave type not found", "Scheduler Error")
        return

    # Get all active employees
    employees = frappe.get_all("Employee", filters={
        "status": "Active"
    }, fields=["name", "employee_name", "company", "creation", "date_of_joining"])

    for emp in employees:
        if not emp.date_of_joining:
            frappe.logger().warning(f"No date_of_joining for {emp.name}")
            continue

        doj = getdate(emp.date_of_joining)

        # Determine from_date based on joining year
        if doj.year == current_year:
            from_date = doj
        else:
            from_date = datetime(current_year, 1, 1).date()

        to_date = datetime(current_year, 12, 31).date()

        # Check for any overlapping leave allocations
        overlapping_allocations = frappe.get_all("Leave Allocation", filters={
            "employee": emp.name,
            "leave_type": leave_type,
            "docstatus": 1  # Only check submitted allocations
        }, fields=["from_date", "to_date", "name"])

        has_overlap = False
        for alloc in overlapping_allocations:
            alloc_from = getdate(alloc.from_date)
            alloc_to = getdate(alloc.to_date)
            if (from_date <= alloc_to and to_date >= alloc_from):
                frappe.logger().info(f"Skipping {emp.name} due to overlap with allocation {alloc.name}")
                has_overlap = True
                break

        if has_overlap:
            continue

        try:
            leave_allocation = frappe.new_doc("Leave Allocation")
            leave_allocation.employee = emp.name
            leave_allocation.employee_name = emp.employee_name
            leave_allocation.leave_type = leave_type
            leave_allocation.from_date = from_date
            leave_allocation.to_date = to_date
            leave_allocation.new_leaves_allocated = allocation_days
            leave_allocation.company = emp.company
            leave_allocation.save()
            leave_allocation.submit()
            frappe.logger().info(f"Bereavement Leave allocated to {emp.name}")
        except Exception:
            frappe.log_error(frappe.get_traceback(), f"Failed for {emp.name}")


@frappe.whitelist()
def allocate_bereavement_leave_enque():
	frappe.enqueue(method="vastu.vastu.scheduler.allocate_bereavement_leave",queue='long',timeout=30000,is_async=True)





# def update_company_in_employee_checkin(batch_size=1000):
#     affected = frappe.db.sql("""
#         UPDATE `tabEmployee Checkin` ec
#         INNER JOIN `tabEmployee` e ON ec.employee = e.name
#         SET ec.custom_company = e.company
#         WHERE ec.custom_company IS NULL
#         LIMIT %s
#     """, (batch_size,))

#     frappe.db.commit()

#     rowcount = frappe.db.sql("SELECT ROW_COUNT()")[0][0]
#     if rowcount:
#         frappe.logger().info(f"[Employee Checkin Sync] Updated {rowcount} rows.")


@frappe.whitelist()
def update_company_in_employee_record(batch_size=1000):
    while True:
        rows_updated = frappe.db.sql("""
            UPDATE `tabEmployee Record Update` ec
            INNER JOIN `tabEmployee` e ON ec.employee = e.name
            SET ec.compnay = e.company
            WHERE ec.compnay IS NULL
            LIMIT %s
        """, (batch_size,))

        frappe.db.commit()

        
        affected = frappe.db.sql("SELECT ROW_COUNT()")[0][0]

        if affected < batch_size:
            break  
 

 
@frappe.whitelist()
def delete_employee_checkin	():
    company_name = "Vastu Housing Finance Corporation Limited"

    if not frappe.db.exists("Company", company_name):
        return

    batch_size = 1000

    checkins = frappe.get_all(
        "Employee Checkin",
        filters={"custom_company": company_name},
        fields=["name"],
        limit=batch_size
    )

    if not checkins:
        return

    for checkin in checkins:
        frappe.delete_doc("Employee Checkin", checkin.name, ignore_permissions=True)

    frappe.db.commit()

    # If there are still more check-ins, enqueue the next batch
    frappe.enqueue(
        "vastu.vastu.scheduler.delete_employee_checkin",   
        queue="default",
        timeout=300
    )

 
#Employee deletion schedular
@frappe.whitelist()
def delete_employee():
    company_name = "Vastu Housing Finance Corporation Limited"

    if not frappe.db.exists("Company", company_name):
        return

    batch_size = 200

    employees = frappe.get_all(
        "Employee",
        filters={"company": company_name},
        fields=["name", "user_id"],
        limit=batch_size
    )

    if not employees:
        return

    for emp in employees:
        if emp.user_id:
            
            frappe.db.sql(
                "DELETE FROM `tabUser Permission` WHERE user = %s",
                (emp.user_id,)
            )

         
        frappe.db.sql(
            "DELETE FROM `tabEmployee` WHERE name = %s",
            (emp.name,)
        )

    frappe.db.commit()

     
    frappe.enqueue(
        "vastu.vastu.scheduler.delete_employee",  
        queue="default",
        timeout=300  
    )

# import frappe
# import json
# import traceback

# def restore_employee_checkins():
# 	start_date = "2025-10-25"
# 	end_date = "2025-10-27"
# 	batch_size = 200

# 	deleted_docs = frappe.get_all(
# 		"Deleted Document",
# 		filters={
# 			"deleted_doctype": "Employee Checkin",
# 			"creation": ["between", [start_date, end_date]],
# 			"restored": 0
# 		},
# 		fields=["name", "deleted_name", "data"],
# 		limit=batch_size
# 	)

# 	if not deleted_docs:
# 		return

# 	for d in deleted_docs:
# 		try:
# 			deleted = frappe.get_doc("Deleted Document", d.name)
# 			data = json.loads(deleted.data)
# 			doc = frappe.get_doc(data)

# 			try:
# 				doc.insert(ignore_permissions=True)
# 			except frappe.DocstatusTransitionError:
# 				doc.docstatus = 0
# 				doc.insert(ignore_permissions=True)

# 			doc.add_comment("Edit", f"Restored {deleted.deleted_name} as {doc.name}")

# 			deleted.new_name = doc.name
# 			deleted.restored = 1
# 			deleted.db_update()

# 			frappe.db.commit()

# 		except Exception as e:
# 			frappe.db.rollback()
# 			error_message = f"Error restoring {d.deleted_name}: {str(e)}\n{traceback.format_exc()}"
# 			frappe.log_error(title="Employee Checkin Restore Error", message=error_message)

# frappe.enqueue(
# 	"vastu.vastu.scheduler.restore_employee_checkins",
# 	queue="default",
# 	timeout=300
# )





import frappe
from frappe.utils import getdate, add_months, nowdate
from datetime import date
from calendar import monthrange

@frappe.whitelist()
def monthly_leave_allocation():
    try:
        from_date = getdate("2025-01-01")
        to_date = getdate("2025-12-31")
        cur_date = getdate(nowdate())

        # ✅ Fetch employees (Active or Resigned) who do NOT have any LPA
        employees = frappe.db.sql("""
            SELECT 
                emp.name,
                emp.company,
                emp.confirmation_status,
                emp.final_confirmation_date,
                emp.date_of_joining,
                emp.relieving_date,
                CASE
                    WHEN LOWER(emp.confirmation_status) = 'confirmed' THEN 'Privilege Leave for Confirmed Employees'
                    ELSE 'Privilege Leave for Employees on Probation'
                END AS leave_type
            FROM `tabEmployee` emp
            WHERE emp.status IN ('Active', 'Resigned')
            AND NOT EXISTS (
                SELECT 1 FROM `tabLeave Policy Assignment` lpa
                WHERE lpa.employee = emp.name
                    AND lpa.docstatus = 1
                    AND lpa.effective_from BETWEEN %s AND %s
            )
        """, (from_date, to_date), as_dict=True)

        # return len(employees)
        for emp in employees:
            emp_name = emp.name
            confirmation_status = emp.confirmation_status or ""
            confirmation_date = emp.final_confirmation_date
            doj = emp.date_of_joining
            relieving_date = emp.relieving_date

            # Determine leave type based on confirmation status
            if confirmation_status.lower() == "confirmed":
                leave_type = "Privilege Leave for Confirmed Employees"
            else:
                leave_type = "Privilege Leave for Employees on Probation"

            # 1️⃣ Sum existing allocations from Leave Ledger Entry (non-carry-forward)
            ledger_total = frappe.db.sql("""
                SELECT COALESCE(SUM(leaves), 0) AS total_allocated
                FROM `tabLeave Ledger Entry`
                WHERE employee = %s
                AND transaction_type IN ('Leave Allocation')
                AND leave_type = %s
                AND docstatus = 1
                AND to_date BETWEEN %s AND %s
                AND (is_carry_forward IS NULL OR is_carry_forward = 0)
            """, (emp_name, leave_type, from_date, to_date), as_dict=True)

            total_allocated = ledger_total[0].total_allocated or 0

            # 2️⃣ Calculate YTD entitlement till current date
            ytd = get_ytd_entitlement(emp_name, cur_date, confirmation_date, confirmation_status, doj, from_date, relieving_date)
            # print(ytd)
            # print(total_allocated)

            frappe.logger().info(f"{emp_name} - YTD Entitlement: {ytd}, Allocated: {total_allocated}")

            # 3️⃣ If YTD > total allocated → allocate difference
            if ytd > total_allocated:
                diff = ytd - total_allocated
                allocate_or_update_leaves(emp_name, leave_type, diff, from_date, to_date)
                frappe.logger().info(f"Allocated additional {diff} leaves for {emp_name} ({leave_type})")
            else:
                frappe.logger().info(f"No new allocation needed for {emp_name}")

        frappe.logger().info("Monthly leave allocation completed successfully.")

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Monthly Leave Allocation Error")
        frappe.logger().error(f"Error in monthly_leave_allocation: {str(e)}")


def allocate_or_update_leaves(emp_name, leave_type, leaves_to_add, from_date, to_date):
    """Safely updates existing allocation or creates a new one without overlap"""
    existing_alloc = frappe.db.sql("""
        SELECT name
        FROM `tabLeave Allocation`
        WHERE employee = %s
          AND leave_type = %s
          AND docstatus = 1
          AND leave_policy_assignment IS NULL
          AND from_date >= %s
          AND to_date <= %s
        LIMIT 1
    """, (emp_name, leave_type, from_date, to_date), as_dict=True)

    if existing_alloc:
        # ✅ Update existing allocation
        alloc_doc = frappe.get_doc("Leave Allocation", existing_alloc[0].name)
        alloc_doc.new_leaves_allocated = (alloc_doc.new_leaves_allocated or 0) + leaves_to_add
        alloc_doc.save(ignore_permissions=True)
        alloc_doc.submit()
        frappe.db.commit()
        frappe.logger().info(f"Updated existing allocation {alloc_doc.name} for {emp_name}: +{leaves_to_add}")
    # else:
    #     # ✅ Create new allocation only if no overlap exists
    #     alloc = frappe.new_doc("Leave Allocation")
    #     alloc.employee = emp_name
    #     alloc.employee_name = frappe.db.get_value("Employee", emp_name, "employee_name")
    #     alloc.leave_type = leave_type
    #     alloc.from_date = from_date
    #     alloc.to_date = to_date
    #     # alloc.leave_policy_assignment = None
    #     alloc.total_leaves_allocated = leaves_to_add
    #     alloc.insert(ignore_permissions=True)
    #     alloc.submit()
    #     frappe.db.commit()
    #     frappe.logger().info(f"Created new allocation for {emp_name}: {leaves_to_add} {leave_type}")


def get_ytd_entitlement(employee, to_date, confirmation_date, confirmation_status, doj, from_date, relieving_date=None):
	from calendar import monthrange

	if not doj:
		return 0

	ytd = 0
	doj = getdate(doj)
	confirmation_date = getdate(confirmation_date) if confirmation_date else None
	relieving_date = getdate(relieving_date) if relieving_date else None

	start_month = date(from_date.year, 1, 1)
	end_month = date(to_date.year, to_date.month, 1)

	current = start_month
	while current <= end_month:
		month_start = current
		last_day = monthrange(current.year, current.month)[1]
		month_end = date(current.year, current.month, last_day)

		# Skip if joined in or after this month
		if doj >= month_start:
			current = add_months(current, 1)
			continue

		# Skip if relieved before this month
		if relieving_date and relieving_date < month_start:
			current = add_months(current, 1)
			continue

		# Default: Probation entitlement
		leave_entitlement = 1

		# Apply confirmed leave only if:
		# 1. Status = Confirmed
		# 2. Confirmation date is before current month (not in same month)
		if confirmation_status == "Confirmed" and confirmation_date:
			if confirmation_date < month_start:
				leave_entitlement = 2.5

		ytd += leave_entitlement
		current = add_months(current, 1)

	return ytd


def get_employees_missing_leave_allocation():
    from_date = getdate("2025-01-01")
    to_date = getdate("2025-12-31")

    employees = frappe.get_all(
        "Employee",
        filters={
            "status": ["in", ["Active", "Resign"]],
            "confirmation_status": ["in", ["On Probation"]],
        },
        fields=["name", "employee_name", "confirmation_status", "final_confirmation_date", "date_of_joining"]
    )

    missing_allocations = []

    for emp in employees:
        if emp.confirmation_status == "Confirmed":
            leave_type = "Privilege Leave for Confirmed Employees"
        else:
            leave_type = "Privilege Leave for Employees on Probation"

        exists = frappe.db.sql("""
            SELECT name
            FROM `tabLeave Allocation`
            WHERE employee = %s
              AND leave_type = %s
              AND docstatus = 1
              AND from_date <= %s
              AND to_date >= %s
            LIMIT 1
        """, (emp.name, leave_type, to_date, from_date), as_dict=True)

        if not exists:
            missing_allocations.append({
                "employee": emp.name,
                "employee_name": emp.employee_name,
                "confirmation_status": emp.confirmation_status,
                "confirmation_date": emp.final_confirmation_date,
                "date_of_joining": emp.date_of_joining
            })

    return missing_allocations


def sheculer_to_allocate_leave_who_dont_have_leave_alllocation():
    # ==== MAIN EXECUTION ====
    from_date = getdate("2025-01-01")
    to_date = getdate("2025-10-31")
    
    missing = get_employees_missing_leave_allocation()
    
    for emp in missing:
        leaves = get_ytd_entitlement(
            emp["employee"],
            to_date,
            emp.get("confirmation_date"),
            emp.get("confirmation_status"),
            emp.get("date_of_joining"),
            from_date
        )
    
        alloc = frappe.new_doc("Leave Allocation")
        alloc.employee = emp["employee"]
        alloc.employee_name = emp["employee_name"]
        alloc.leave_type = "Privilege Leave for Confirmed Employees" if emp["confirmation_status"] == "Confirmed" else "Privilege Leave for Employees on Probation"
        alloc.from_date = emp.get("date_of_joining")
        alloc.to_date = to_date
        alloc.new_leaves_allocated = leaves
        # alloc.total_leaves_allocated = leaves
        alloc.insert(ignore_permissions=True)
        alloc.submit()
        frappe.db.commit()
    
        frappe.logger().info(f"✅ Created allocation for {emp['employee']} ({leaves} leaves)")

@frappe.whitelist()
def sheculer_to_allocate_leave_who_dont_have_leave_alllocation_enque():
	frappe.enqueue(method="vastu.vastu.scheduler.sheculer_to_allocate_leave_who_dont_have_leave_alllocation",queue='long',timeout=30000,is_async=True)

@frappe.whitelist()
def monthly_leave_allocation_enque():
	frappe.enqueue(method="vastu.vastu.scheduler.monthly_leave_allocation",queue='long',timeout=30000,is_async=True)

