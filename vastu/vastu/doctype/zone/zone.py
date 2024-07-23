# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.desk.reportview import get_match_cond

class Zone(Document):
	pass
	

@frappe.whitelist()
def role_wise_users(doctype, txt, searchfield, start, page_len, filters, as_dict=False):
	users = frappe.db.sql("""
				SELECT DISTINCT te.name,te.employee_name
				FROM tabUser usr
				INNER JOIN `tabHas Role` role
				ON usr.name = role.parent
				LEFT JOIN `tabEmployee` te ON te.user_id = usr.name
				where role.role ='{role}' and role.parenttype='{parenttype}' AND te.employee_name like %(txt)s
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
	