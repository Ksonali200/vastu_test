# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Zone(Document):
	pass
	

@frappe.whitelist()
def role_wise_users(doctype, txt, searchfield, start, page_len, filters, as_dict=False):
	users = frappe.db.sql("""SELECT DISTINCT te.name,te.employee_name
				FROM tabUser usr
				INNER JOIN `tabHas Role` role
				ON usr.name = role.parent
				LEFT JOIN `tabEmployee` te ON te.user_id = usr.name
				where role.role =%(role)s and role.parenttype=%(parenttype)s""",
				{"role":filters.get('role'), "parenttype": "User"})
	return users
	
