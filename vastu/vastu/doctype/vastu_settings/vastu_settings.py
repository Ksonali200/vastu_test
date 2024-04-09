# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from datetime import date, timedelta, datetime

class VastuSettings(Document):
	@frappe.whitelist()
	def send_mail(self):
		from vastu.api import check_absent_employee
		if self.date:
			check_absent_employee(self.date)
		else:
			check_absent_employee()

@frappe.whitelist()
def add_tree_view_to_designation():
	frappe.db.set_value("DocType","Designation","is_tree",1)

@frappe.whitelist()
def make_workorder_connection_link():
	try:
		print("--------------")
		# linked_document = frappe.db.get_value("DocType Link",{
		# 		"link_doctype": "Employee Confirmation", "link_fieldname": "employee"},"name")
		# print("------linked_document-----------",linked_document)
		# linked_doc = frappe.get_doc("DocType Link",linked_document)
		# linked_doc.group = "Lifecycle"
		# linked_doc.save()
		# frappe.db.commit()
		if not frappe.db.exists("DocType Link", {"link_doctype": "Employee Confirmation", "link_fieldname": "employee"}):
			print("--in if")
			doc = frappe.new_doc("DocType Link")
			doc.parent = "Employee Confirmation"
			doc.parentfield = "links"
			doc.parenttype = "DocType"
			doc.link_doctype = "Employee Confirmation"
			doc.link_fieldname = "employee"
			doc.group ="Lifecycle"
			doc.insert(ignore_permissions=True)
			print("--------------------------s",doc.name)
			frappe.db.commit()

		if not frappe.db.exists("DocType Link", {"link_doctype": "Employee Termination", "link_fieldname": "employee"}):
			print("--in if")
			doc = frappe.new_doc("DocType Link")
			doc.parent = "Employee Termination"
			doc.parentfield = "links"
			doc.parenttype = "DocType"
			doc.link_doctype = "Employee Termination"
			doc.link_fieldname = "employee"
			doc.group ="Exit"
			doc.insert(ignore_permissions=True)
			print("--------------------------s",doc.name)
			frappe.db.commit()
	except Exception as e:
		frappe.log_erroe(e)





	