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
		
	def on_submit(self):
		if self.employee_pre_joining:
			pre_join = frappe.get_doc("Employee Pre Joining",self.employee_pre_joining)
			pre_join.branch = self.branch
			pre_join.l1_manager = self.l1_manager
			pre_join.l1_manager_name = self.l1_manager_name
			pre_join.l1_manager_code = self.l1_manager_code
			pre_join.l2_manager = self.l2_manager
			pre_join.l2_manager_name = self.l2_manager_name
			pre_join.l2_manager_code = self.l2_manager_code
			pre_join.hr_manager = self.branch_hr_manager
			pre_join.hr_manager_name = self.branch_hr_manager_name
			pre_join.hr_manager_email = self.company_email
			pre_join.save()
				 


		 