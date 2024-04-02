
import frappe
from frappe import _
from frappe.utils.background_jobs import enqueue


@frappe.whitelist()
def get_vastu_settings():
	vastu_settings = frappe.get_doc("Vastu Settings","Vastu Settings")
	if vastu_settings:
		return vastu_settings
	else:
		return False


@frappe.whitelist()
def employee_confirmation_daily_reminder():
	try:
		vastu_settings = get_vastu_settings()
		query = """	SELECT name,employee_name,designation,department,final_confirmation_date,l1_manager,
			reports_to_name,l2_manager,l2_manager_name,hr_manager,hr_manager_name,
			DATEDIFF(final_confirmation_date,CURDATE()) as datediff 
			FROM tabEmployee where confirmation_status != 'Confirmed'"""
		pending_confirmation = frappe.db.sql(query,debug =1,as_dict=1)
		if pending_confirmation:
			pending_confirmation = [ employee for employee in pending_confirmation if employee.get('datediff') < 15 ]
			for employee in pending_confirmation:
				print("--",employee)
				send_pre_incubation_offer_email(employee)
	except Exception as e:
		frappe.log_error(e)



@frappe.whitelist()
def send_pre_incubation_offer_email(doc):
	try:
		email_doc = frappe.get_doc("Email Account","Notifications")
		if email_doc:
			print("-doc.l1_manager--",doc.l1_manager)
			email_args = {
				"recipients": doc.l1_manager,
				# "cc" : [doc.l2_manager,doc.hr_manager],
				"sender": email_doc.email_id,
				"subject": "Notification: Completion of Probation Period of {0}".format(doc.get("employee_name")),
				"message": frappe.render_template("templates/email/employee_confirmation_daily_reminder.html", {"doc": doc}),
				"now": True,
			}
		enqueue(method=frappe.sendmail, queue='short', timeout=300, is_async=True, delayed=False, **email_args)
	except Exception as e:
		frappe.log_error(e)
    

