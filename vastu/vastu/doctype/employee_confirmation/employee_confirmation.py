# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import nowdate


class EmployeeConfirmation(Document):

	def on_submit(self):
		try:
			if self.confirmation_status == "Confirm":
				employee_doc = frappe.get_doc("Employee",self.employee)
				if employee_doc:
					employee_doc.final_confirmation_date = nowdate()
					employee_doc.save()
					frappe.db.commit()
		except Exception as e:
			frappe.log_error(e)
	    