# Copyright (c) 2025, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import json

class TestCheckin(Document):
	pass

import frappe
import json

@frappe.whitelist()
def addcheckin(data):
	data = json.loads(data)
	# frappe.throw("test")
	# Safety check
	if not data:
		return {"count": 0, "status": "empty"}
	
	for d in data:
		if not frappe.db.exists("Employee Checkin",{'time':d.get("time"),'employee': d.get("employee")}):
			emp = frappe.new_doc("Employee Checkin")
			emp.employee = d.get("employee")
			emp.employee_name = d.get("employee_name")
			emp.log_type = d.get("log_type")
			emp.time = d.get("time")
			emp.shift = "Normal"
			emp.shift_start = d.get("shift_start")
			emp.shift_end = d.get("shift_end")
			emp.shift_actual_start = d.get("shift_actual_start")
			emp.shift_actual_end = d.get("shift_actual_end")
			emp.device_id = d.get("device_id")
			emp.skip_auto_attendance = d.get("skip_auto_attendance")
			emp.company = d.get("custom_company")
			# emp.insert(ignore_permissions=True)
			emp.save()
		else :
			emp1 = frappe.new_doc("Skipped Employee Checkin")
			emp1.employee = d.get("employee")
			emp1.employee_name = d.get("employee_name")
			emp1.log_type = d.get("log_type")
			emp1.time = d.get("time")
			emp1.shift = "Normal"
			emp1.shift_start = d.get("shift_start")
			emp1.shift_end = d.get("shift_end")
			emp1.shift_actual_start = d.get("shift_actual_start")
			emp1.shift_actual_end = d.get("shift_actual_end")
			emp1.device_id = d.get("device_id")
			emp1.skip_auto_attendance = d.get("skip_auto_attendance")
			emp1.company = d.get("custom_company")
			# emp.insert(ignore_permissions=True)
			emp1.save()

	# frappe.db.commit()
	return {"count": len(data), "status": "ok"}