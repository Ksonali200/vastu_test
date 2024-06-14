# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import add_days,nowdate
from frappe.model.mapper import get_mapped_doc


class EmployeeAbsconding(Document):

	def after_insert(self):
		self.first_warning = nowdate()
		self.second_warning = add_days(nowdate(),3)
		self.save()
		frappe.db.commit()

			

	