# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class EmployeeRecordUpdate(Document):
	def validate(self):
		if self.workflow_state in['Submitted','Rejected']:
			employee_doc = frappe.get_doc("Employee",self.employee)
			if employee_doc:
				user_id = get_user_id(employee_doc.get('hr_manager'))
				if not user_id:
					frappe.throw("Employee record updatation not allowed due to <b> HR Manager not assigned to employee</b>")

				elif frappe.session.user != user_id:
					frappe.throw("Only assigned HR Manager can approve Employee record updatation")
				elif frappe.session.user == user_id:
					# to update record property in Employee Master
					emp_rec = frappe.get_doc('Employee',{'name':self.employee})
					# emp_rec.status = 'Left'
					for i in self.update_details:
						if i.fieldname == 'date_of_joining':
							emp_rec.update({i.fieldname:datetime.strptime(i.new, '%d-%m-%Y')})
						else:	
							emp_rec.update({i.fieldname:i.new})
					emp_rec.save()
					frappe.msgprint("Employee record properties updated successfully")
	
	def on_submit(self):
		pass

		# # to update record property in Employee Master
		# emp_rec = frappe.get_doc('Employee',{'name':self.employee})
		# # emp_rec.status = 'Left'

		# for i in self.update_details:
		# 	if i.fieldname == 'date_of_joining':
		# 		emp_rec.update({i.fieldname:datetime.strptime(i.new, '%d-%m-%Y')})
		# 	else:	
		# 		emp_rec.update({i.fieldname:i.new})
		# emp_rec.save()
		# frappe.msgprint("Employee record properties updated successfully")



def get_user_id(employee):
	if employee:
		user_id = frappe.db.get_value("Employee",{'name':employee},"user_id")
		return user_id if user_id else False
	

@frappe.whitelist()
def get_employee_fields_label():
	fields = []
	for df in frappe.get_meta("Employee").get("fields"):
		if df.fieldtype in [
			"Data","Select","Link","Small Text","Date","Check","Int","Float"
		]:
			if df.fieldname not in [
				"lft","rgt","old_parent","create_user_permission","user_id"
			]:
				fields.append({"value": df.fieldname, "label": df.label})
	return fields