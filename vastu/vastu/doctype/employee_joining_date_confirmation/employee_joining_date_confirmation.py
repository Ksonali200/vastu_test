# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

# import frappe
import frappe
from frappe.model.document import Document

class EmployeeJoiningDateConfirmation(Document):

	def validate(self):
		if self.branch:
			branch_doc=frappe.get_doc("Branch", self.branch)
			for i in branch_doc.custom_entity_manager:
				self.branch_hr_manager = i.manager
				self.branch_hr_manager_name = i.manager_name
				self.company_email = i.company_email
		
