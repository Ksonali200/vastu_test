import frappe
from frappe.permissions import (
	add_user_permission,
	get_doc_permissions,
	has_permission,
	remove_user_permission,
	set_user_permission_if_allowed,
)
from frappe.utils import nowdate,getdate
from datetime import date
from frappe.utils.background_jobs import enqueue

def after_insert(doc,method):
	if not doc.shift:
		doc.shift = 'Normal'
		doc.save()
		
@frappe.whitelist()
def fetch_emp_shift(employee):
	shift = frappe.db.get_value('Employee', {'name':employee},'default_shift')
	if shift:
		return shift
	else:
		frappe.throw('Please add default shift of the employee {0} from Employee master'.format(employee))