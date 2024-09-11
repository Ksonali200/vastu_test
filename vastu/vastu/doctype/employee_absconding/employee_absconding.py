# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import add_days,nowdate
from frappe.model.mapper import get_mapped_doc
from frappe.model.naming import make_autoname
from frappe.model.rename_doc import rename_doc



class EmployeeAbsconding(Document):

	def after_insert(self):
		self.first_warning = nowdate()
		self.second_warning = add_days(nowdate(),3)
		# self.db_set("warning_1_absconding_name", self.name)
		frappe.db.commit()

	# def autoname(self):
	# 	prefix = "WLV_."+self.employee+".#"
	# 	x = make_autoname(prefix)[0:-1]
	# 	self.name = x	
 
	# def on_update_after_submit(self):
	# 	print("1111111111111111")
	# 	print("...........",self.workflow_state, self.name)
	# 	if self.name != self.warning_1_absconding_name+"_2":
	# 		print("...........",self.workflow_state)
	# 		new_name = self.name+"_2"
	# 		print("---------------",new_name)
	# 		doc = frappe.get_doc("Employee Absconding", self.name)
	# 		rename_doc(doc=doc, old=doc.warning_1_absconding_name, new=new_name, force=True)
	# 		print("===============================================")
 