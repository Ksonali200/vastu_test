# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class EmployeeTermination(Document):
	def before_submit(self):
		if not self.approved_by:
			frappe.throw("Please ensure that you have obtained approval before submitting. ")
