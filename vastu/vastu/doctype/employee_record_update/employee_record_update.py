# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class EmployeeRecordUpdate(Document):
	def validate(self):
		self.validate_property()

		if self.workflow_state in['Submitted','Rejected']:
			employee_doc = frappe.get_doc("Employee",self.employee)
			if employee_doc:
				user_id = employee_doc.get('hr_manager')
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

	def validate_property(self):
		print(self.update_details)
		atachment_mandatory_properties = ['first_name','middle_name','last_name','date_of_birth'
			'gender','marital_status','marriage_date','personal_email','cell_number','pan_number'
			'aadhar_number','name_as_per_aadhar','is_disabled','blood_group','current_address','permanent_address',
			'person_to_be_contacted',]
		for prop in self.update_details:
			print("******",prop.get('property'))
			print("******",prop.get('fieldname'))
		# 
		print("---------validate_property---------------",self)
	
	def on_submit(self):
		pass

def get_user_id(employee):
	if employee:
		user_id = frappe.db.get_value("Employee",{'name':employee},"user_id")
		return user_id if user_id else False
	
@frappe.whitelist()
def get_employee_fields_label(employee):
	
	user_id = get_user_id(employee)
	fieldtype = [
		"Data","Select","Link","Small Text","Date","Check","Int","Float"
	]
	
	
	if frappe.session.user == user_id:
		# For "Role : Employee"

		allowed_fields_for_employee =['first_name','middle_name','last_name','date_of_birth','gender',
			'marital_status','marriage_date','personal_email','cell_number','pan_number','aadhar_number',
			'name_as_per_aadhar','is_disabled','blood_group','current_address','permanent_address',
			'person_to_be_contacted','custom_mother_tongue']

		atachment_mandatory_fields ={ 
			'first_name':1,'middle_name': 1,'last_name': 1,'date_of_birth': 1,'gender': 0,'marital_status': 1,
			'marriage_date': 1,'personal_email': 0,'cell_number':0,'pan_number': 1,'aadhar_number': 1,
			'name_as_per_aadhar': 1,'is_disabled': 1,'blood_group': 1,'current_address': 1,'permanent_address': 1,
			'person_to_be_contacted': 0,'custom_mother_tongue': 0
		}			
		fields = []

		for df in frappe.get_meta("Employee").get("fields"):
			print("-----------------------------------------------")
			print("-",df.fieldname)
			if df.fieldname in allowed_fields_for_employee:
				print("-- df.fieldname-",df.fieldname)
				if df.fieldtype in fieldtype:
					if df.fieldname not in ["lft","rgt","old_parent","create_user_permission","user_id"]:
						print("df.fieldname",df.fieldname)
						attach = atachment_mandatory_fields.get(df.fieldname)
						fields.append({"value": df.fieldname, "label": df.label,"attachment":attach})
		return fields

	else:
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