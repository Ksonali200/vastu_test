# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.model.naming import make_autoname

class FloatingHolidays(Document):

	def autoname(self):
		dt = self.date.split("-")

		prefix = self.floating_holiday + " - " + dt[0] + ".#"
		x = make_autoname(prefix)[0:-1]
		self.name = x
	
	