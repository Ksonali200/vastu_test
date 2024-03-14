
import frappe
from frappe import _

@frappe.whitelist()
def get_vastu_settings():
	vastu_settings = frappe.get_doc("Vastu Settings","Vastu Settings")
	if vastu_settings:
		return vastu_settings
	else:
		return False


@frappe.whitelist()
def employee_confirmation_monthly_reminder():
	try:
		vastu_settings = get_vastu_settings()
		if vastu_settings.get('employee_confirmation_monthly_reminder'):
			print("=============================",vastu_settings.get('employee_confirmation_monthly_reminder'))
		else:
			print("=============================",vastu_settings.get('employee_confirmation_monthly_reminder'))

	except Exception as e:
		frappe.log_error(e)
	