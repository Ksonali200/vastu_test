# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc
from frappe.model.naming import make_autoname

class EmployeeTermination(Document):
	def on_submit(self):
		emp_doc = frappe.get_doc("Employee", self.employee)
		emp_doc.db_set("status","Inactive")
		emp_doc.db_set("relieving_date",self.termination_date)
		if emp_doc.user_id:
				user_doc = frappe.get_doc("User", emp_doc.user_id)
				user_doc.db_set("enabled", 0)
		frappe.db.commit()

	def before_submit(self):
		if not self.approved_by:
			frappe.throw("Please ensure that you have obtained approval before submitting. ")

	def autoname(self):
		prefix = "TMV_."+self.employee+".#"
		x = make_autoname(prefix)[0:-1]
		self.name = x

	def on_cancel(self):
		emp_doc = frappe.get_doc("Employee", self.employee)
		emp_doc.db_set("status","Active")
		emp_doc.db_set("relieving_date",None)
		if emp_doc.user_id:
				user_doc = frappe.get_doc("User", emp_doc.user_id)
				user_doc.db_set("enabled", 1)
		frappe.db.commit()

@frappe.whitelist()
def create_employee_separation(source_name, target_doc=None):
	if not frappe.db.get_value("Employee Separation", {"name":"source_name"}, "name"):
		target_doc = get_mapped_doc("Employee Termination", source_name, {"Employee Termination": {
				"doctype": "Employee Separation",
				"field_map": {
					"employee": "employee",
				}
			},
		})
		return target_doc


# @frappe.whitelist()
# @frappe.validate_and_sanitize_search_inputs
# def filter_employee(doctype, txt, searchfield, start, page_len, filters):
# 	return frappe.db.sql("""Select employee, employee_name from `tabEmployee Resignation` where workflow_state = 'Submitted' GROUP BY employee""")
	