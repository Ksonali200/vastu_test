# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import add_days


class EmployeeResignation(Document):
	def validate(self):
		if self.for_self == 1 and self.declaration !=1:
			frappe.throw("Please check confirmation")

		if self.for_self == 1 and not self.upload_undertaking:
			frappe.throw("Please upload Undertaking")

	def after_insert(self):
		if self.employee:
			employee_doc = frappe.get_doc("Employee",self.employee)
			if employee_doc.get('notice_number_of_days'):
				self.notice_days = int(employee_doc.get('notice_number_of_days'))
				self.calculate_expected_relieving_date()
			else:
				if employee_doc.get('confirmation_status') == "Confirm":
					self.notice_days = frappe.db.get_single_value("HR Templates Settings", "confirm_employee_notice_days")
					self.calculate_expected_relieving_date()
				else:
					self.notice_days = frappe.db.get_single_value("HR Templates Settings", "confirm_employee_notice_days")
					self.calculate_expected_relieving_date()
			self.applied_role = self.get_applied_role()
			self.save()
			frappe.db.commit()

	def calculate_expected_relieving_date(self):
		self.expected_relieving_date = add_days(self.resignation_date,self.notice_days)

	def get_applied_role(self):
		if "HR Manager" in frappe.get_roles(frappe.session.user):
			return "HR"
		elif "L2 Manager" in frappe.get_roles(frappe.session.user):
			return "L2"
		elif "L1 Manager" in frappe.get_roles(frappe.session.user):
			return "L1"
		else: 
			return "employee"

@frappe.whitelist(allow_guest=True)
def validate_employee(employee):
	if employee:
		user_id = frappe.db.get_value("Employee",{'name':employee},"user_id")
		return user_id if user_id else False

@frappe.whitelist(allow_guest=True)
def download_file():
	undertaking_template = frappe.db.get_single_value("HR Templates Settings", "undertaking_template")
	if undertaking_template:
		return undertaking_template
