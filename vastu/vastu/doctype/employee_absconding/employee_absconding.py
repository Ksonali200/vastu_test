# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import add_days,nowdate
from frappe.model.mapper import get_mapped_doc
from frappe.model.naming import make_autoname
from frappe.model.rename_doc import rename_doc



class EmployeeAbsconding(Document):

	def validate(self):
		if self.workflow_state == 'Submitted':
			self.first_warning = nowdate()
			emp_doc = frappe.get_doc("Employee", self.employee)
			emp_doc.db_set("status","Inactive")
			emp_doc.db_set("relieving_date",self.absconding_date)
			if emp_doc.user_id:
				user_doc = frappe.get_doc("User", emp_doc.user_id)
				user_doc.db_set("enabled", 0)
			frappe.db.commit()
		
		if self.workflow_state == 'Closed':
			emp_doc = frappe.get_doc("Employee", self.employee)
			emp_doc.db_set("status","Active")
			emp_doc.db_set("relieving_date"," ")
			 
			if emp_doc.user_id:
				user_doc = frappe.get_doc("User", emp_doc.user_id)
				user_doc.db_set("enabled", 1)
			frappe.db.commit()


	def after_insert(self):
		# self.first_warning = nowdate()
		self.second_warning = add_days(nowdate(),3)
		self.db_set("warning_1_absconding_name", self.name)
		frappe.db.commit()

	def autoname(self):
		prefix = "WLV_."+self.employee+".#"
		x = make_autoname(prefix)[0:-1]
		self.name = x	

	def on_cancel(self):
		if self.workflow_state == "Cancelled":
			emp_doc = frappe.get_doc("Employee", self.employee)
			emp_doc.db_set("status","Active")
			emp_doc.db_set("relieving_date"," ")
			frappe.db.commit()
			if emp_doc.user_id:
				user_doc = frappe.get_doc("User", emp_doc.user_id)
				user_doc.db_set("enabled", 1)
			frappe.db.commit()

		


	@frappe.whitelist()
	def update_on_workflow_action(self, docname):
		if self.name != self.warning_1_absconding_name+"_2":
			new_name = self.name+"_2"
			doc = frappe.get_doc("Employee Absconding", docname)
			rename_doc(doc=doc, old=doc.warning_1_absconding_name, new=new_name, force=True)
		return 1