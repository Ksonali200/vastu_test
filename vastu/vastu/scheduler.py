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



	
@frappe.whitelist()
def get_vastu_settings():
	vastu_settings = frappe.get_doc("Vastu Settings","Vastu Settings")
	if vastu_settings:
		return vastu_settings
	else:
		return False



# @frappe.whitelist()
# def send_email_for_last_working_days():
# 	todays_date = date.today()
# 	print("........",todays_date)

# 	employee_list = []
# 	emp = frappe.db.sql("""SELECT name from `tabEmployee` where status = 'Resigned' and relieving_date = '{0}' and relieving_date is not NULL """.format(todays_date), as_dict=1)
# 	print(".....11!!!!!!!!!!........",emp)
# 	if emp:
# 		for i in emp:
# 			print("...................222...........",i)
# 			emp_doc = frappe.get_doc("Employee", i.get('name'))
# 			employee_list.append(emp_doc.email_id)

# 	frappe.sendmail(recipients=email,
# 					sender = '  ',
# 					subject= subject,
# 					message= msg,
# 					attachments=x,
# 					now=True)	


@frappe.whitelist()
def disable_report():
	x = frappe.get_doc("Report","Employee Details")
	x.db_set("disable_prepared_report",1)

	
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
		enqueue(method=frappe.sendmail, queue='short', timeout=300, is_async=True, delayed=False, **email_args)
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
		enqueue(method="vastu.vastu.scheduler.calculate_age_of_employee_in_batches",get_emp_data=emp,queue='long',timeout=6000)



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
def generate_backdated_attendance_in_batches_1():
	batch_size = 200
	emp_list = frappe.get_all("Employee", filters={'holiday_list':'Gujarat Holiday List 2025','status': ['!=', 'Inactive']}, fields=["name", "employee_name", "default_shift", "company"])
	print(".............emp_list............",len(emp_list))
	for j in emp_list:
		todays_date = datetime.now()
		end_date = todays_date - timedelta(45)
		print(".....end_date.....",end_date)
		get_emp_checkin = frappe.db.sql("""SELECT employee, employee_name,time from `tabEmployee Checkin` where time >= '{0}' and log_type = 'IN' and employee = '{1}' order by time desc """.format(end_date.date(), j.name), as_dict =1)
		total_employees = len(get_emp_checkin)
		# batches = (total_employees + batch_size - 1) // batch_size
		# print("........................................batches................................................",batches)
		# yy = 1
		# for batch in range(batches):
		# 	# print("...................yy..................................",yy)
		# 	# yy += 1
		# 	batch_start = batch * batch_size
		# 	batch_end = batch_start + batch_size
		# 	emp = get_emp_checkin[batch_start:batch_end]
		# 	print("...........emp..........",emp)
		# 	print("...........emp(len)..........",len(emp))
		xx = 1
		for row in get_emp_checkin:
			print("......................xx..................................",xx)
			xx += 1
			date1 = (row.get('time')).date()
			get_attendance = frappe.db.sql("""SELECT name, employee,employee_name, status from `tabAttendance` where date(attendance_date) = '{0}' and employee_name = '{1}' """.format(date1, row.get('employee_name')), as_list=1)
			print("...............get_attendance............",get_attendance)
			if get_attendance:
				print("...............1................")
				if get_attendance[0][3] == 'Absent':
					frappe.db.set_value('Attendance', {'name':get_attendance[0][0]}, 'status', 'Present')
					frappe.db.commit()
				elif get_attendance[0][3] == 'Present':
					print(".............2..............")
					pass
				else:
					pass
			else:
				print("..............3................")
				get_company = frappe.get_value('Employee', {'name':row.get('employee')}, 'company')
				get_shift = frappe.get_value('Employee', {'name':row.get('employee')}, 'default_shift')
				if not frappe.db.exists("Attendance",{'attendance_date':str(date1), 'employee': row.get('employee')}):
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
					print(".................4...........")
				
		# enqueue(method="vastu.vastu.scheduler.employee_backdated_attendance",employees=emp,queue='long',timeout=6000)


@frappe.whitelist()
def generate_backdated_attendance_in_batches():
	batch_size = 200
	todays_date = datetime.now()
	end_date = todays_date - timedelta(16)
	get_emp_checkin = frappe.db.sql("""SELECT employee, employee_name,time from `tabEmployee Checkin` where time >= '{0}' and log_type = 'IN' order by time desc """.format(end_date.date(), todays_date.date()),as_dict =1)
	total_employees = len(get_emp_checkin)
	batches = (total_employees + batch_size - 1) // batch_size
	for batch in range(batches):
		batch_start = batch * batch_size
		batch_end = batch_start + batch_size
		emp = get_emp_checkin[batch_start:batch_end]
		enqueue(method="vastu.vastu.scheduler.employee_backdated_attendance",employees=emp,queue='long',timeout=12000)


@frappe.whitelist()
def employee_backdated_attendance(employees=None):
	for row in employees:
		date1 = (row.get('time')).date()
		get_attendance = frappe.db.sql("""SELECT name, employee,employee_name, status from `tabAttendance` where date(attendance_date) = '{0}' and employee_name = '{1}' """.format(date1, row.get('employee_name')), as_list=1)
		if get_attendance:
			if get_attendance[0][3] != 'Present':
				frappe.db.set_value('Attendance', {'name':get_attendance[0][0]}, 'status', 'Present')
				frappe.db.commit()
			elif get_attendance[0][3] == 'Present':
				pass
			else:
				pass
		else:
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

	get_emp_fields_list = ['name', 'creation', 'modified', 'modified_by', 'owner', 'docstatus', 'idx', 'employee', 'naming_series', 'first_name', 'middle_name', 'last_name', 'employee_name', 'gender', 'date_of_birth', 'salutation', 'date_of_joining', 'image', 'status', 'user_id', 'create_user_permission', 'company', 'department', 'employee_number', 'designation', 'reports_to', 'branch', 'scheduled_confirmation_date', 'final_confirmation_date', 'contract_end_date', 'notice_number_of_days', 'date_of_retirement', 'cell_number', 'personal_email', 'company_email', 'prefered_contact_email', 'prefered_email', 'unsubscribed', 'current_address', 'current_accommodation_type', 'permanent_address', 'permanent_accommodation_type', 'person_to_be_contacted', 'emergency_phone_number', 'relation', 'attendance_device_id', 'holiday_list', 'ctc', 'salary_currency', 'salary_mode', 'bank_name', 'bank_ac_no', 'iban', 'marital_status', 'family_background', 'blood_group', 'health_details', 'passport_number', 'valid_upto', 'date_of_issue', 'place_of_issue', 'bio', 'resignation_letter_date', 'relieving_date', 'held_on', 'new_workplace', 'leave_encashed', 'encashment_date', 'reason_for_leaving', 'feedback', 'lft', 'rgt', 'old_parent', '_user_tags', '_comments', '_assign', '_liked_by', 'employment_type', 'grade', 'job_applicant', 'default_shift', 'expense_approver', 'leave_approver', 'shift_request_approver', 'payroll_cost_center', 'health_insurance_provider', 'health_insurance_no', 'pan_number', 'provident_fund_account', 'ifsc_code', 'micr_code', 'custom_sign', 'name_as_per_aadhar', 'fathers_name', 'age', 'abbreviates', 'parent_designation', 'l2_manager', 'hr_manager', 'business_vertical', 'function', 'sub_function', 'branch_name', 'branch_cost_center', 'city', 'area', 'state_bifurcation', 'state', 'zone', 'spoke', 'confirmation_status', 'esic_applicable', 'esi_number', 'lwf_applicable', 'nps_account_number', 'aadhar_number', 'pf_applicable', 'uan_number', 'pf_grosslimit', 'food_card_number', 'marriage_date', 'photo_uploaded', 'is_disabled', 'type_of_disability', 'reports_to_name', 'l2_manager_name', 'hr_manager_name', 'l1_manager', 'custom_test', 'previous_l2_manager', 'previous_hr_manager', 'exit_manager', 'exit_manager_name', 'custom_pip_status', 'sent_confirmation', 'pip_status', 'custom_employee_pre_joning', 'entity_date_of_joining', 'sub_department', 'custom_mother_tongue', 'custom_cibil_report', 'custom_medical_fitness_certificate', 'custom_resignation_acceptance_mail', 'custom_self_declaration', 'custom_cancelled_chequepassbook', 'custom_highest_education_certificate__marksheet', 'custom_hr_compliance_form', 'custom_passport_size_photo', 'previous_exit_manager', 'aadhar_card_document', 'pan_card_document', 'previous_reports_to', 'previous_l1_manager', 'job_requisition', 'custom_requested_by_email', 'custom_requested_by_name', 'custom_number_of_children', 'custom_api_key', 'custom_api_secret', 'custom_abbreviation', 'custom_citizenship', 'custom_probation_period', 'custom_percentage_of_disability', 'custom_religion', 'custom_l2_manager_code', 'custom_hr_manager_code', 'custom_is_geo_fencing', 'custom_branch_address', 'custom_is_whatsapp_no', 'custom_branch_code', 'custom_is_geo_fencings', 'custom_aadhar__pan_linked_status']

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


# @frappe.whitelist()
# def generate_backdated_attendance_in_batches():
# 	batch_size = 200
# 	todays_date = datetime.now()
# 	end_date = todays_date - timedelta(5)
# 	get_emp_checkin = frappe.db.sql("""SELECT employee, employee_name,time from `tabEmployee Checkin` where time >= '{0}' and log_type = 'IN' order by time desc """.format(end_date.date(), todays_date.date()),as_dict =1)
# 	total_employees = len(get_emp_checkin)
# 	batches = (total_employees + batch_size - 1) // batch_size
# 	for batch in range(batches):
# 		batch_start = batch * batch_size
# 		batch_end = batch_start + batch_size
# 		emp = get_emp_checkin[batch_start:batch_end]
# 		enqueue(method="vastu.vastu.scheduler.employee_backdated_attendance",employees=emp,queue='long',timeout=6000)



# @frappe.whitelist()
# def employee_backdated_attendance(employees=None):
# 	for row in employees:
# 		date1 = (row.get('time')).date()
# 		get_attendance = frappe.db.sql("""SELECT name, employee,employee_name, status from `tabAttendance` where date(attendance_date) = '{0}' and employee_name = '{1}' """.format(date1, row.get('employee_name')), as_list=1)
# 		if get_attendance:
# 			if get_attendance[0][3] == 'Absent':
# 				frappe.db.set_value('Attendance', {'name':get_attendance[0][0]}, 'status', 'Present')
# 				frappe.db.commit()
# 			elif get_attendance[0][3] == 'Present':
# 				pass
# 			else:
# 				pass
# 		else:
# 			get_company = frappe.get_value('Employee', {'name':row.get('employee')}, 'company')
# 			get_shift = frappe.get_value('Employee', {'name':row.get('employee')}, 'default_shift')
# 			attendance = frappe.new_doc('Attendance')
# 			attendance.employee = row.get('employee')
# 			attendance.employee_name = row.get('employee_name')
# 			attendance.attendance_date = str(date1)
# 			attendance.status = 'Present'
# 			attendance.company = get_company
# 			if get_shift:
# 				attendance.shift = get_shift
# 			attendance.save(ignore_permissions=True)
# 			attendance.submit()
# 			frappe.db.commit()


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

		# else:
		# 	course_lesson_list = frappe.get_all("Course Lesson", filters={'course':lms_enroll_doc.course})
		# 	x = len(course_lesson_list)

		# 	course_progress_list = frappe.get_all("LMS Course Progress",filters={'member':lms_enroll_doc.member ,'course':lms_enroll_doc.course},order_by="creation asc")
		# 	y = len(course_progress_list)

		# 	if x == y and y > 0:
		# 		course_progress_doc = frappe.get_doc("LMS Course Progress",course_progress_list[-1].name)
		# 		# Format it to exclude microseconds
		# 		formatted_timestamp = course_progress_doc.creation.strftime("%Y-%m-%d %H:%M:%S")
		# 		# lms_enroll_doc.db_set("custom_end_date",formatted_timestamp)

		# 		print("..........",len(course_lesson_list))

# @frappe.whitelist()
# def update_enrollment_for_end():
# 	x = frappe.get_all("LMS Enrollment",filters={"custom_end_date": ["is", "set"],'progress':["<=", 99]})
# 	for i in x:
# 		xx = frappe.get_doc("LMS Enrollment",i.name)
# 		xx.db_set("custom_end_date",None)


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
	frappe.enqueue(method="vastu.vastu.scheduler.attendance_create_for_submit_leave_application",queue='long', timeout=6000 ,is_async=True)


@frappe.whitelist()
def attendance_create_for_submit_leave_application():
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
def attendance_create_for_submit_attendance_request():
	# att_request_list = frappe.get_all("Attendance Request", filters={'workflow_state':['in','Submitted','Approved']})
	emp_list = frappe.get_all("Employee",filters={'status': ['!=', 'Inactive']})
	for i in emp_list:
		att_request_list = frappe.get_all("Attendance Request", filters={'employee':i.name,'workflow_state':'Submitted'})
		for req in att_request_list:
			req_doc = frappe.get_doc("Attendance Request", req.name)
			# req_doc.db_set("docstatus",1)
			attendance_list = frappe.db.exists("Attendance", {'employee':req_doc.employee, 'attendance_request':req_doc.name})
			if not attendance_list:
				req_doc.on_submit()
				print(".........req_doc........",req_doc.name)



@frappe.whitelist()
def update_resignation_docstatus():
	emp_list = frappe.db.sql("""SELECT name from `tabEmployee Resignation` where workflow_state = "Submitted" """, as_dict=1)
	for i in emp_list:
		frappe.db.set_value("Employee Resignation", i.name, "docstatus", 1)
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
# def delete_lms_enrollment():
# 	emp_doc =frappe.db.sql(""" SELECT tle.name FROM `tabLMS Enrollment` tle LEFT JOIN `tabEmployee` te ON te.user_id = tle.member WHERE te.status = 'Inactive' AND te.user_id IS NOT NULL AND tle.course = 'KYC & AML (Old)'; """ , as_dict=1)
# 	for i in emp_doc:
# 		emp_doc = frappe.get_doc("LMS Enrollment", i.name)
# 		employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "LMS Enrollment", "for_value": emp_doc.name, "user": emp_doc.member})
# 		if employee_user_permission_exists:
# 			frappe.delete_doc("User Permission", employee_user_permission_exists, ignore_permissions =True)

# 		employee_course_permission = frappe.db.exists("User Permission", {"allow": "LMS Course", "for_value": emp_doc.course, "user": emp_doc.member})
# 		if employee_course_permission:
# 			frappe.delete_doc("User Permission", employee_course_permission, ignore_permissions =True)

# 		frappe.delete_doc("LMS Enrollment", emp_doc.name, ignore_permissions =True)


# @frappe.whitelist()
# def delete_course():
# 	emp_course_progress = frappe.get_all("LMS Course Progress", filters={'course':'KYC & AML (Old)'})
# 	for i in emp_course_progress:
# 		course = frappe.get_doc("LMS Course Progress",i.name)
# 		frappe.delete_doc("LMS Course Progress", i.name, ignore_permissions =True)




# @frappe.whitelist()
# def delete_lms_certificate():
# 	lms_certificate = frappe.db.sql(""" SELECT tlc.name FROM `tabLMS Certificate` tlc LEFT JOIN `tabEmployee` te ON te.user_id = tlc.member AND te.user_id IS NOT NULL AND tlc.course = 'KYC & AML (Old)'; """ , as_dict=1)
# 	for i in lms_certificate:
# 		lms_doc = frappe.get_doc("LMS Certificate",i.name)
# 		employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "LMS Certificate", "for_value": lms_doc.name, "user": lms_doc.member})
# 		if employee_user_permission_exists:
# 			frappe.delete_doc("User Permission", employee_user_permission_exists, ignore_permissions =True)

# 		frappe.delete_doc("LMS Certificate", i.name, ignore_permissions =True)

# @frappe.whitelist()
# def deletelms_quiz_submission():
# 	lms_submission = frappe.db.sql(""" SELECT tlqs.name FROM `tabLMS Quiz Submission` tlqs where tlqs.course = 'KYC & AML (Old)'; """ , as_dict=1)
# 	for i in lms_submission:
# 		frappe.delete_doc("LMS Quiz Submission", i.name, ignore_permissions =True)



@frappe.whitelist()
def leave_allocation_for_confirmaed_employee():
	current_date = datetime.now()
	first_day = current_date.replace(day=1)
	last_day = current_date.replace(day=calendar.monthrange(current_date.year, current_date.month)[1])

	# first_day_next_month
	if current_date.month == 12:
		next_month = 1
		year = current_date.year + 1
	else:
		next_month = current_date.month + 1
		year = current_date.year

	first_day_next_month = datetime(year, next_month, 1)
	# last_day_next_month
	if next_month == 12:  
		month_after_next = 1
		year_after_next = year + 1
	else:
		month_after_next = next_month + 1
		year_after_next = year

	first_day_after_next_month = datetime(year_after_next, month_after_next, 1)

	last_day_next_month = first_day_after_next_month - timedelta(days=1)

	emp_list = frappe.get_all("Employee", filters={"status": 'Active', "final_confirmation_date": ["is", "set"], 'final_confirmation_date': ["between",  (first_day, last_day)]})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee", i.name)
		x = 0
		leave_allocation = frappe.get_all("Leave Allocation", filters= {'employee': emp_doc.name, 'leave_type': 'Privilege Leave for Employees on Probation'})
		if leave_allocation:
			for j in leave_allocation:
				leavea_app_docs = frappe.get_doc("Leave Allocation" , j.name)
				x += leavea_app_docs.total_leaves_allocated
				frappe.db.set_value("Leave Allocation", j.name, "to_date", last_day)

		leave_application = frappe.get_all("Leave Application", filters={'employee':i.name , 'leave_type': 'Privilege Leave for Employees on Probation'})

		total_leave_days = 0
		for i in leave_application:
			leavea_app_doc = frappe.get_doc("Leave Application" , i.name)
			total_leave_days += leavea_app_doc.total_leave_days

		

		xx = x-total_leave_days
		ppp = xx+2.5

		new_leave_allocation = frappe.new_doc("Leave Allocation")
		new_leave_allocation.employee = emp_doc.name
		new_leave_allocation.leave_type = "Privilege Leave for Confirmed Employees"
		new_leave_allocation.new_leaves_allocated = ppp
		new_leave_allocation.from_date = first_day_next_month
		new_leave_allocation.to_date = last_day_next_month
		new_leave_allocation.save()
		new_leave_allocation.submit()


@frappe.whitelist()
def leave_allocation_for_onprobation_employee():
	#Testing Scheduler
	vastu_setting = frappe.get_single("Vastu Settings")
	vastu_setting.db_set("leave_allocation", frappe.utils.now())

	current_date = datetime.now().date()

	#using current date of month fetch first day of date & last day of date
	first_day = current_date.replace(day=1)
	last_day = current_date.replace(day=calendar.monthrange(current_date.year, current_date.month)[1])
	
	# using current date of month fetch next year of first day of date & last day of date
	next_year = current_date.year + 1
	first_day_next_year = date(next_year, 1, 1)
	last_day_next_year = date(next_year, 12, 31)

	# using current date fetch next month of first day
	next_month = current_date.replace(day=28) + timedelta(days=4)  
	first_day_next_month = next_month.replace(day=1)

	emp_list = frappe.get_all("Employee",filters={'date_of_joining':['between',(first_day,last_day)],'status':'Active' ,'confirmation_status':'On Probation'})
	x = 1
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee",i.name)
		x += 1
		new_leave_allocation = frappe.new_doc("Leave Allocation")
		new_leave_allocation.employee = emp_doc.name
		new_leave_allocation.leave_type = "Privilege Leave for Employees on Probation"
		new_leave_allocation.new_leaves_allocated = 1
		new_leave_allocation.from_date = first_day_next_month
		new_leave_allocation.to_date = last_day_next_year
		new_leave_allocation.save()
		new_leave_allocation.submit()


@frappe.whitelist()
def leave_allocation_for_floating_leave_joiningdate():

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
		new_leave_allocation.leave_type = "Floating Leaves"
		new_leave_allocation.new_leaves_allocated = 2
		new_leave_allocation.from_date = emp_doc.date_of_joining
		new_leave_allocation.to_date = last_day_of_current_year
		new_leave_allocation.save()
		new_leave_allocation.submit()



@frappe.whitelist()
def leave_allocation_for_floating_leave():
	current_date = datetime.now().date()

	#using current date of month fetch first day of date & last day of date
	first_day = current_date.replace(day=1)
	last_day = current_date.replace(day=calendar.monthrange(current_date.year, current_date.month)[1])

	# using current date of month fetch current year of first day of date & last day of date
	current_year = current_date.year
	first_day_of_current_year = date(current_year, 1, 1)
	last_day_of_current_year = date(current_year, 12, 31)

	emp_list = frappe.get_all("Employee",filters={'status':'Active'})
	for i in emp_list:
		emp_doc = frappe.get_doc("Employee",i.name)
		floating_leave_allocation_exists = frappe.db.exists("Leave Allocation", 
				{'employee':emp_doc.employee, 'leave_type':'Floating Leaves', 'from_date':['between',(first_day_of_current_year,last_day_of_current_year)] })
		if not floating_leave_allocation_exists:
			from_date = None
			if emp_doc.date_of_joining >= first_day:
				from_date = emp_doc.date_of_joining
			else:
				from_date = first_day

			new_leave_allocation = frappe.new_doc("Leave Allocation")
			new_leave_allocation.employee = emp_doc.name
			new_leave_allocation.leave_type = "Floating Leaves"
			new_leave_allocation.new_leaves_allocated = 2
			new_leave_allocation.from_date = from_date
			new_leave_allocation.to_date = last_day_of_current_year
			new_leave_allocation.save()
			new_leave_allocation.submit()








# @frappe.whitelist()
# def change_leave_allocation_enddate():
# 	emp_list = ['06888','V2185','V2174','V2173','V2167','V2074','V2040','V1385','07906']
# 	for i in emp_list:
# 		print("......1.......",i)
# 		leave_allocation = frappe.get_all("Leave Allocation", filters= {'employee': i, 'leave_type': 'Privilege Leave for Employees on Probation','docstatus':1,'from_date':'2024-01-01'})
# 		print("..............leave_allocation................",leave_allocation)
# 		for j in leave_allocation:
# 			frappe.db.set_value("Leave Allocation", j.name, "to_date", '2024-12-02')
# 			frappe.db.commit()	



# @frappe.whitelist()
# def delete_attendance():
# 	emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]], "holiday_list" : 'Maharashtra Holiday List'})
# 	for i in emp_list:
# 		emp_doc = frappe.get_doc("Employee", i.name)
# 		attendance_list = frappe.get_all("Attendance", filters={"Employee":emp_doc.name, "attendance_date" : '2024-11-20'})
# 		for j in attendance_list:
# 			attendance_doc = frappe.get_doc("Attendance",j.name)
# 			if attendance_doc.docstatus == 1:
# 				attendance_doc.cancel()
# 			frappe.delete_doc("Attendance", attendance_doc.name, ignore_permissions =True)


# @frappe.whitelist()
# def set_recover_days():
# 	# resignation_list = frappe.get_all("Employee Resignation", filters={"waive_off": ["is", "set"], "holiday_list" : 'Maharashtra Holiday List'})
# 	resignation_list = frappe.db.sql("""SELECT name from `tabEmployee Resignation` where waive_off = 'No' and waive_off is not NULL """, as_dict=1)
# 	print(".........11.........",resignation_list)
# 	print(".........22..........",len(resignation_list))
# 	for i in resignation_list:
# 		res_doc = frappe.get_doc("Employee Resignation", i.get('name'))
# 		print(".......3.....",res_doc.name)

# 		if type(res_doc.expected_relieving_date) != str:
# 			expected_relieving_date = res_doc.expected_relieving_date
# 		else:
# 			expected_relieving_date = datetime.strptime(res_doc.expected_relieving_date, "%Y-%m-%d").date()

# 		if type(res_doc.approved_relieving_date) != str:
# 			approved_relieving_date = res_doc.approved_relieving_date
# 		else:		
# 			approved_relieving_date = datetime.strptime(res_doc.approved_relieving_date, "%Y-%m-%d").date()

# 		total_days = approved_relieving_date - expected_relieving_date
# 		# print(".....44.....",type(total_days))
# 		print(".....444.....",total_days)

# 		res_doc.db_set("recover_days", abs(total_days.days))
# 		print(".........55")

# @frappe.whitelist()
# def user_password():
# 	user = frappe.get_all("User",filters={'enabled': 1})
# 	for i in user:
# 		# users = frappe.get_doc("User",i.name)
# 		frappe.db.set_value("User", i.name, "new_password", 'admin@1234')
# 		frappe.db.commit()
# 		print("............................Successfully...................................")

		




@frappe.whitelist()
def update_attendance_via_vs(attendance_date):
	batch_size = 200
	get_emp_checkin = frappe.db.sql("""SELECT name,time, employee, employee_name from `tabEmployee Checkin` where date(time) >= '{0}' - INTERVAL 1 DAY order by time desc""".format(attendance_date), as_dict=1, debug=1)	
	total_employees = len(get_emp_checkin)
	batches = (total_employees + batch_size - 1) // batch_size
	for batch in range(batches):
		batch_start = batch * batch_size
		batch_end = batch_start + batch_size
		emp = get_emp_checkin[batch_start:batch_end]
		enqueue(method="vastu.vastu.scheduler.employee_backdated_attendance_via_vs",employees=emp,queue='long',timeout=6000)




@frappe.whitelist()
def employee_backdated_attendance_via_vs(employees=None):
	for row in employees:
		date1 = (row.get('time')).date()
		get_attendance = frappe.db.sql("""SELECT name, employee,employee_name, status from `tabAttendance` where date(attendance_date) = '{0}' and employee = '{1}' and employee_name = '{2}' """.format(date1, row.get('employee') ,row.get('employee_name')), as_list=1)
		if get_attendance:
			if get_attendance[0][3] == 'Absent':
				frappe.db.set_value('Attendance', {'name':get_attendance[0][0]}, 'status', 'Present')
				frappe.db.commit()
			elif get_attendance[0][3] == 'Present':
				pass
			else:
				pass
		else:
			pass


# @frappe.whitelist()
# def update_floating_leaves_type():
# 	today = date.today()
# 	first_date_of_year = date(today.year, 1, 1)
# 	last_date_of_year = date(today.year, 12, 31)
# 	floating_holidays = frappe.get_all("Floating Holidays", filters={'date': ["between",  (first_date_of_year, last_date_of_year)]}, fields=['*'])
# 	print("....................",len(floating_holidays))
# 	print("....................",floating_holidays)


@frappe.whitelist()
def delete_confirm_leave_allocate():
	emp_list = frappe.get_all("Employee Confirmation", filters={'workflow_state':'Submitted'})
	emp = len(emp_list)
	# print("........111111.....",emp)
	confirm = []
	leave_apps = []
	for i in emp_list:
		emp_conf = frappe.get_doc("Employee Confirmation", i.name)
		leave_allocate = frappe.get_all("Leave Allocation", filters={'employee':emp_conf.employee, 'leave_type':'Privilege Leave for Confirmed Employees'})
		if len(leave_allocate) > 0:
			confirm.append(leave_allocate)
		for i in leave_allocate:
			leave_doc = frappe.get_doc("Leave Allocation", i.name)
			leave_doc.cancel()
			frappe.delete_doc("Leave Allocation", leave_doc.name, ignore_permissions =True)

			# leave_app = frappe.get_all("Leave Application", filters={"employee":leave_doc.employee, 'leave_type':'Privilege Leave for Confirmed Employees'})
			# if len(leave_app) >0:
			# 	leave_apps.append(leave_app)




# @frappe.whitelist()
# def create_confirm_leave_allocates():
# 	emp_list = frappe.get_all("Employee Confirmation", filters={'workflow_state':'Submitted', 'confirmation_status':'Confirmed' })
# 	x = 1
# 	for i in emp_list:
# 		emp_conf = frappe.get_doc("Employee Confirmation", i.name)
# 		if emp_conf.employee not in ['05226','07998','08087','08104','08037','07972','07993','V2426','07872','07880','07842','07870','07940','07909','07899','V2425','V2433']:
# 			emp_conf.confirmed_leave_allocate()
# 			print("..............sucssefully..........",x)
# 			x += 1

		
		
# 		# if emp_conf.employee not in ['08081','07981','07998','08087','08104','08037','07972','07993','V2426','07872','V2414','07880','07842','07870','07940','07909','07899','05226''V2425','V2433','V2421']:
		



	# holiday_list = [
		
		# {
		# 	'new' : 'Andhra Pradesh Holiday List 2025',
		# 	'old' : 'Andhra Pradesh Holiday List'
		# },
		# {
		# 	'new' : 'Uttarakhand Holiday List 2025',
		# 	'old' : 'Uttarakhand Holiday List'
		# },
		# {
		# 	'new' : 'Gujarat Holiday List 2025',
		# 	'old' : 'Gujarat Holiday List'
		# },
		# {
		# 	'new' : 'Delhi Holiday List 2025',
		# 	'old' : 'Delhi Holiday List'
		# },
		# {
		# 	'new' : 'Karnataka Holiday List 2025',
		# 	'old' : 'Karnataka Holiday List'
		# },
		# {
		# 	'new' : 'Telangana Holiday List 2025',
		# 	'old' : 'Telangana Holiday List'
		# },
		# {
		# 	'new' : 'Tamil Nadu Holiday List 2025',
		# 	'old' : 'Tamil Nadu Holiday List'
		# },
		# {
		# 	'new' : 'Uttar Pradesh Holiday List 2025',
		# 	'old' : 'Uttar Pradesh Holiday List'
		# },
		# {
		# 	'new' : 'Telangana Holiday List 2025',
		# 	'old' : 'Telangana Holiday List'
		# },
		# {
		# 	'new' : 'Chhattisgarh Holiday List 2025',
		# 	'old' : 'Chhattisgarh Holiday List'
		# },
		# {
		# 	'new' : 'Maharashtra Holiday List 2025',
		# 	'old' : 'Maharashtra Holiday List'
		# },
		# {
		# 	'new' : 'Madhya Pradesh Holiday List 2025',
		# 	'old' : 'Madhya Pradesh Holiday List'
		# },
	# ]
@frappe.whitelist()
def fix_attendance():
	holiday_list = [
		{
			'new': 'Madhya Pradesh Holiday List 2025',
			'old': 'Madhya Pradesh Holiday List'
		},
	]
	try:
		
		for holiday in holiday_list:
			x = ['0095']
			emp_list = frappe.get_all(
				"Employee", 
				filters={'branch':['in',x] ,'holiday_list': holiday.get('new'), 'status': ['!=', 'Inactive']},
				pluck="name"
			)

			batch_size = 10
			for i in range(0, len(emp_list), batch_size):
				batch = emp_list[i:i + batch_size]

				for emp_name in batch:
					delete_attendance(emp_name)
					emp_checkin_fix(emp_name)
					frappe.db.set_value("Employee", emp_name, "holiday_list", holiday.get('old'))

				frappe.db.commit()

		shift_doc = frappe.get_doc("Shift Type", 'Normal')
		shift_doc.process_auto_attendance()

		for i in range(0, len(emp_list), batch_size):
			batch = emp_list[i:i + batch_size]
			for emp_name in batch:
				set_attendance_request(emp_name)

		frappe.db.commit()

	except Exception as e:
		frappe.db.rollback()
		frappe.throw(f"An error occurred: {str(e)}")


@frappe.whitelist()
def delete_attendance(employee):
	print("........1....")
	frappe.db.sql("""DELETE FROM tabAttendance WHERE employee = %s""", (employee,))
	frappe.db.commit()


@frappe.whitelist()
def emp_checkin_fix(employee):
	print("......2......")
	emp_checkins = frappe.get_all("Employee Checkin", filters={'employee': employee})
	for checkin in emp_checkins:
		frappe.db.set_value("Employee Checkin", checkin.name, "attendance", None)
		frappe.db.set_value("Employee Checkin", checkin.name, "skip_auto_attendance", 0)
	frappe.db.commit()	


@frappe.whitelist()
def set_attendance_request(employee):
	print("......3.......")
	approved_requests = frappe.get_all("Attendance Request", filters={'employee': employee, 'workflow_state':['in','Submitted','Approved']})
	for req in approved_requests:
		req_doc = frappe.get_doc("Attendance Request", req.name)
		req_doc.on_submit()



@frappe.whitelist()
def emp_chekin_set_shift():
	x = ['09885']
	emp_list = frappe.get_all("Employee", filters={'status': ['!=', 'Inactive'],'branch':['in',x]})
	print("............",len(emp_list))
	for j in emp_list:
		emp_chekin_list = frappe.get_all("Employee Checkin", filters={'employee': j.name })
		print(".........emp_chekin_list.............",len(emp_chekin_list))
		n = 1
		for i in emp_chekin_list:
			emp_chekin_doc = frappe.get_doc("Employee Checkin", i.name)
			if not emp_chekin_doc.shift:
				emp_chekin_doc.shift = 'Normal'
				# emp_chekin_doc.shift_end = None
				# emp_chekin_doc.shift_start = None
				# emp_chekin_doc.shift_actual_end = None
				# emp_chekin_doc.shift_actual_start = None
				emp_chekin_doc.save()
				frappe.db.commit()
				print("...........................",n)
				print("...........................",i.name)
				n+=1




# @frappe.whitelist()
# def emp_chekin_set_shift():
# 	# x = ['VF994']
# 	# x = ['VF994']
# 	emp_list = frappe.get_all("Employee", filters={'status': ['!=', 'Inactive'], 'employee':'09885'})
# 	print("............",len(emp_list))
# 	n = 1
# 	for j in emp_list:
# 		emp_chekin_list = frappe.get_all("Employee Checkin", filters={'employee': j.name ,'shift':['is','not set']})
# 		# print(".........emp_chekin_list.............",len(emp_chekin_list))
# 		for i in emp_chekin_list:
# 			try:
# 				emp_chekin_doc = frappe.get_doc("Employee Checkin", i.name)
# 				if not emp_chekin_doc.shift:
# 					emp_chekin_doc.shift = 'Normal'
# 					emp_chekin_doc.save()
# 					frappe.db.commit()
# 					print("...........................",n)
# 					print("...........................",i.name)
# 					n+=1
# 			except Exception as e:
# 				print("...........................",n)
# 				print("...........................",i.name)
# 				n+=1
# 				pass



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





		# if not frappe.db.exists("Leave Application",{'amended_from':i.name}):
		# 	print(".................",i.name)
		# 	attendance_list = frappe.get_all("Attendance",filters={'leave_application':i.name,})
		# 	print("................attendance_list...................",attendance_list)
		# 	if attendance_list:
		# 		for j in attendance_list:
		# 			emp_checkin = frappe.get_all("Employee Checkin", filters={'attendance':j.name})
		# 			print(",,,,,,,,,emp_checkin,,,,,,,,,",emp_checkin)
		# 			if not emp_checkin:
		# 				frappe.delete_doc("Attendance", j.name, ignore_permissions =True)
		# 				print("...............attendance.............")

		# 		frappe.delete_doc("Leave Application", i.name, ignore_permissions =True)
		# 		print("...........succssefullyy..............")
		# 	else:
		# 		frappe.delete_doc("Leave Application", i.name, ignore_permissions =True)
		# 		print("...........succssefullyy..............")
				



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


# @frappe.whitelist()
# def delete_sent_and_error_email_queue():
# 	email_queues = frappe.get_all('Email Queue', filters={'status': 'Error'}, fields=['name'])
# 	for email in email_queues:
# 		frappe.delete_doc('Email Queue', email['name'], force=True)
# 		print(".........")
# 	frappe.db.commit()


@frappe.whitelist()
def test():
	# Set Progress 100 and End date for which has created LMS submission(completed Assessment)
	lms_enroll_list = frappe.get_all("LMS Enrollment",filters={'course':['in',['Induction HFC - Credit & Risk','The Power of Concise Communication']],'custom_end_date':['is','not set']})
	x = 0
	for i in lms_enroll_list:
		lms_enroll_doc = frappe.get_doc("LMS Enrollment",i.name)
		lms_submission_list = frappe.get_all("LMS Quiz Submission",filters={'course':lms_enroll_doc.course,'member':lms_enroll_doc.member},order_by="creation asc")
		if len(lms_submission_list)> 0:
			lms_submission = frappe.get_doc("LMS Quiz Submission", lms_submission_list[0].name)
			print(".......",lms_enroll_doc.name)
			x +=1
			# lms_enroll_doc.db_set("progress",100)
			# lms_enroll_doc.db_set("custom_end_date",lms_submission.creation)
	print(".....x.......",x)		


# Set Progress 100 for which has PDF link
@frappe.whitelist()
def test_1():
	lms_enroll_list = frappe.get_all("LMS Enrollment",filters={'course':'kyc-aml','progress':0})
	for i in lms_enroll_list:
		lms_enroll_doc = frappe.get_doc("LMS Enrollment",i.name)
		lms_progress_list = frappe.get_all("LMS Course Progress",filters={'course':lms_enroll_doc.course,'member':lms_enroll_doc.member})
		if len(lms_progress_list)> 0:
			lms_enroll_doc.db_set("progress",50)
