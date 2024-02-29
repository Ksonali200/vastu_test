# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class VastuSettings(Document):
	pass

@frappe.whitelist()
def add_tree_view_to_designation():
	frappe.db.set_value("DocType","Designation","is_tree",1)
