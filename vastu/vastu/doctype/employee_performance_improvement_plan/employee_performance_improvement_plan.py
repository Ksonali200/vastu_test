# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import json
import frappe
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc
from frappe.desk.form.utils import  add_comment
from frappe.utils import nowdate,getdate



class EmployeePerformanceImprovementPlan(Document):
			

	def on_submit(self):
		try:
			employee_doc = frappe.get_doc("Employee",self.employee)
			if employee_doc:
				employee_doc.pip_status = "On PIP"
				pip_start_date = self.pip_start_date.strftime("%B %d, %Y")
				pip_end_date = self.pip_end_date.strftime("%B %d, %Y")
				content = "Employee will be participating in a Performance Improvement Plan from <b> {0} </b> to <b> {1} </b>".format(pip_start_date,pip_end_date)
				employee_doc.save()
				add_comment("Employee",employee_doc.get('name'),content,frappe.session.user,frappe.session.user_fullname)
				frappe.db.commit()
		except Exception as e:
			raise e
	
	def before_update_after_submit(self):
		try:
			if self.pip_state == 'PIP 1' and self.pip_end_date:
				self.pip_date = self.pip_end_date
				frappe.db.commit()
			if self.pip_start_date > self.pip_end_date:
				frappe.throw("PIP Start Date can not be greater than PIP End Date")
			if self.workflow_state == "Closed":
				employee_doc = frappe.get_doc("Employee",self.employee)
				if employee_doc:
					employee_doc.pip_status = ""
					pip_close_date = frappe.utils.getdate(frappe.utils.nowdate()).strftime("%B %d, %Y")
					content = "The employee's participation in the Performance Improvement Plan (PIP) concluded on at {0}".format(pip_close_date)
					add_comment("Employee",employee_doc.get('name'),content,frappe.session.user,frappe.session.user_fullname)
					employee_doc.save()
					frappe.db.commit()

		except Exception as e:
			raise e


	def on_cancel(self):
		try:
			employee_doc = frappe.get_doc("Employee",self.employee)
			if employee_doc:
				employee_doc.pip_status = ""
				employee_doc.save()
				frappe.db.commit()

		except Exception as e:
			raise e

# @frappe.whitelist()
# def create_employee_termination(source_name, target_doc=None):
# 	if not frappe.db.get_value("Employee Termination", {"name":"source_name"}, "name"):

# 		doc_list = get_mapped_doc("Employee Performance Improvement Plan", source_name, {"Employee Performance Improvement Plan": {
# 				"doctype": "Employee Termination",
# 				"field_map": {
# 					"employee": "employee",
# 				}
# 			},
# 		})
# 		return doc_list

@frappe.whitelist()
def add_reason(name,employee,action,reason):
	if action == "Close":
		pip_close_date = frappe.utils.getdate(frappe.utils.nowdate()).strftime("%B %d, %Y")
		content = "The employee's participation in the Performance Improvement Plan (PIP) concluded on at {0} due to '{1}'".format(pip_close_date,reason)
		add_comment("Employee",employee,content,frappe.session.user,frappe.session.user_fullname)
		frappe.db.set_value("Employee Performance Improvement Plan",name,"reason_for_close",reason)
		frappe.db.commit()

	if action == "Cancel":
		pip_close_date = frappe.utils.getdate(frappe.utils.nowdate()).strftime("%B %d, %Y")
		content = "The employee's participation in the Performance Improvement Plan (PIP) cancelled on at {0} due to '{1}'".format(pip_close_date,reason)
		add_comment("Employee",employee,content,frappe.session.user,frappe.session.user_fullname)
		frappe.db.set_value("Employee Performance Improvement Plan",name,"reason_for_cancle",reason)
		frappe.db.commit()


@frappe.whitelist()
def create_employee_termination(source_name, target_doc=None):
	def set_missing_values(source, target):
		employee_doc = frappe.get_doc("Employee",source.employee)
		if employee_doc:
			target.offer_date = employee_doc.get('scheduled_confirmation_date')
			target.branch = employee_doc.get('branch')
			target.designation = employee_doc.get('designation')
			target.parent_designation = employee_doc.get('parent_designation')
			target.personal_email = employee_doc.get('personal_email')
			target.company_email = employee_doc.get('company_email')
			
		
	doclist = get_mapped_doc("Employee Performance Improvement Plan",
		source_name,{
			"Employee Performance Improvement Plan": {
				"doctype": "Employee Termination",
				"field_map": {
					"employee": "employee",
				},
			}
        },
        target_doc,
        set_missing_values,
        ignore_permissions=True)
	return doclist



 
	

