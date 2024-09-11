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
 
	# def on_update(self):
	# 	if self.workflow_state == "Sent 2nd Warning":
	# 		new_name = "WLV_"+self.name+"_2"
	# 		rename_doc(doc=self,  new=new_name, force=True)
