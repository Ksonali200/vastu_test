# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class EmployeeResignation(Document):
	def validate(self):
		if "HR Manager" in frappe.get_roles(frappe.session.user):
			pass
		elif "Employee" in frappe.get_roles(frappe.session.user):
			if not self.upload_undertaking:
				frappe.throw("hhhhhhhhhhhh")




@frappe.whitelist(allow_guest=True)
def download_file():
	undertaking_template = frappe.db.get_single_value("HR Templates", "undertaking_template")
	if undertaking_template:
		return undertaking_template
