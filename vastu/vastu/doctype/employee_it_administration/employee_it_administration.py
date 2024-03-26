# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class EmployeeITAdministration(Document):

	def on_submit(self):
		if self.employee and self.company_email and self.password:
			frappe.db.set_value("Employee", self.employee, "company_email", self.company_email)
			frappe.db.commit()

