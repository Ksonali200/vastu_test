# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc


class EmployeePerformanceImprovementPlan(Document):
	pass


@frappe.whitelist()
def create_employee_separation(source_name, target_doc=None):
	if not frappe.db.get_value("Employee Separation", {"name":"source_name"}, "name"):
		target_doc = get_mapped_doc("Employee Performance Improvement Plan", source_name, {"Employee Performance Improvement Plan": {
				"doctype": "Employee Separation",
				"field_map": {
					"employee": "employee",
				}
			},
		})
		return target_doc
