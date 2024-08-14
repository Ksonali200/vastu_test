# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import nowdate,getdate,now
from datetime import datetime

class EmployeeRecordUpdate(Document):
	def validate(self):
    # Limit For Employee Record Update

		x = self.date
		y = (str(x)).split('-')
		if int(y[2]) > 15:
			frappe.throw("User Can not Allow Update Record After 15th date of the Month")

     
		if self.workflow_state in ['Draft']:
			for i in self.update_details:
				if i.get('require_attachment') == 1:
					file_name = self.get_attachment(i)
					if file_name:
						self.add_as_attachment(file_name)

		if self.workflow_state in ['Submitted']:
			employee_doc = frappe.get_doc("Employee",self.employee)
			if employee_doc:
				user_id = employee_doc.get('hr_manager')
				if not user_id:
					frappe.throw("Employee record updatation not allowed due to <b> HR Manager not assigned to employee</b>")

				elif frappe.session.user != user_id:
					frappe.throw("Only assigned HR Manager can approve Employee record updatation")
				
				elif frappe.session.user == user_id:
					# to update record property in Employee Master

					for i in self.update_details:
						if i.fieldname == 'date_of_joining':
							employee_doc.update({i.fieldname:datetime.strptime(i.new, '%d-%m-%Y')})
						elif i.fieldname == 'marital_status':
							employee_doc.update({i.fieldname:i.new})
							employee_doc.update({'marriage_date':i.marriage_date})

						else:
							employee_doc.update({i.fieldname:i.new})
							if i.get('require_attachment') == 1:
								employee_doc.append("custom_employee_documents",{
									'document_name':i.property,
									'uploaded_on':now(),
									'document_attachment': i.add_attachment
								})
								file_name = self.get_attachment(i)
								if file_name:
									self.add_attachment_to_employee_master(file_name)
								
					employee_doc.save()
					self.upate_family_details()	
					frappe.msgprint("Employee record properties updated successfully")

       

	def get_attachment(self,record):
		if record.add_attachment:
			file_name = frappe.get_value("File",{'file_url':record.add_attachment},"name")
			return file_name if file_name else 0
			
	def add_attachment_to_employee_master(self,file_name):
		if file_name:
			file_doc = frappe.get_doc("File",file_name)
			if file_doc:
				attach_doc = frappe.new_doc("File")
				print("file_doc.file_url",file_doc.file_url)
				attach_doc.file_name = file_doc.file_name
				attach_doc.file_type = file_doc.file_type
				attach_doc.file_size = file_doc.file_size
				attach_doc.file_url = file_doc.file_url
				attach_doc.content_hash = file_doc.content_hash
				attach_doc.attached_to_doctype = "Employee"
				attach_doc.attached_to_name = self.employee
				attach_doc.attached_to_field = "document_attachment"
				attach_doc.is_private = file_doc.is_private
				attach_doc.save()
				frappe.db.commit()

	def add_as_attachment(self,file_name):
		if file_name:
			file_doc = frappe.get_doc("File",file_name)
			if file_doc:
				file_doc.attached_to_doctype = "Employee Record Update"
				file_doc.attached_to_name = self.name
				file_doc.attached_to_field = "add_attachment"
				file_doc.save()
				frappe.db.commit()
			
	def on_submit(self):
		pass


	@frappe.whitelist()
	def get_family_details(self, employee):
		doc = frappe.get_doc('Employee', employee)
		return doc
    
	@frappe.whitelist()
	def upate_family_details(self):
		doc = frappe.get_doc('Employee', self.employee)
		print(doc)

		doc.custom_family_details = []
		for i in self.family_details:
			doc.append("custom_family_details",{
				"full_name":i.full_name,
				"date_of_birth":i.date_of_birth,
				"age":i.age,
				"gender":i.gender,
				"relation":i.relation,
				
		})
		doc.save()	

@frappe.whitelist()
def get_user_id(employee):
	if employee:
		user_id = frappe.db.get_value("Employee",{'name':employee},"user_id")
		return user_id if user_id else False
	
@frappe.whitelist()
def get_employee_fields_label(employee):
	if employee:
		
		employee_doc = frappe.get_doc("Employee",employee)
		user_id = employee_doc.get('user_id')

		l1_manager = employee_doc.get('l1_manager')
		l2_manager = employee_doc.get('l2_manager')
		hr_manager = employee_doc.get('hr_manager')

		fieldtype = [
			"Data","Select","Link","Small Text","Date","Check","Int","Float"
		]
		not_allowed_field =["lft","rgt","old_parent","create_user_permission","user_id","sent_confirmation"]

		if frappe.session.user == user_id:
        # if user_id == frappe.session.user:

			allowed_fields_for_employee = [
				'first_name','middle_name','last_name','date_of_birth','gender',
				'marital_status','marriage_date','personal_email','cell_number','pan_number','aadhar_number',
				'name_as_per_aadhar','is_disabled','blood_group','current_address','permanent_address',
				'person_to_be_contacted','custom_mother_tongue']

			atachment_mandatory_fields ={ 
				'first_name':1,'middle_name': 1,'last_name': 1,'date_of_birth': 1,'gender': 0,'marital_status': 0,
				'marriage_date': 1,'personal_email': 0,'cell_number':0,'pan_number': 1,'aadhar_number': 1,
				'name_as_per_aadhar': 1,'is_disabled': 1,'blood_group': 1,'current_address': 1,'permanent_address': 1,
				'person_to_be_contacted': 0,'custom_mother_tongue': 0
			}			
		else:
			allowed_fields_for_employee = [
				'l1_manager','l2_manager']

			atachment_mandatory_fields ={ 
				'l1_manager':0, 'l2_manager':0
			}		



		fields = []
		print("ooooooooooooo",fields)
		for df in frappe.get_meta("Employee").get("fields"):
			if df.fieldname in allowed_fields_for_employee:
				if df.fieldtype in fieldtype:
					if df.fieldname not in not_allowed_field:
						attach = atachment_mandatory_fields.get(df.fieldname)
						fields.append({"value": df.fieldname, "label": df.label,"attachment":attach})
		return fields
	
		# elif frappe.session.user == l1_manager:
		# 	print("......")
			
		# 	fields = []
		# 	print(">>>>>",fields)
		# 	allowed_fields_for_l1_manager =['l1_manager','l2_manager']
		# 	print(".........",allowed_fields_for_l1_manager)

		# 	for df in frappe.get_meta("Employee").get("fields"):
		# 		if df.fieldname in allowed_fields_for_l1_manager:			
		# 			if df.fieldtype in fieldtype:
		# 				if df.fieldname not in not_allowed_field:
		# 					fields.append({"value": df.fieldname, "label": df.label})
		# 	return fields

		# elif frappe.session.user == l2_manager:
			
		# 	fields = []
		# 	print("......ooo")
		# 	allowed_fields_for_l1_manager =['l1_manager','l2_manager']
		# 	print("lllllll",allowed_fields_for_l1_manager)

		# 	for df in frappe.get_meta("Employee").get("fields"):
		# 		if df.fieldname in allowed_fields_for_l1_manager:			
		# 			if df.fieldtype in fieldtype:
		# 				if df.fieldname not in not_allowed_field:
		# 					fields.append({"value": df.fieldname, "label": df.label})
		# 	return fields

		# elif frappe.session.user == hr_manager:
		
		# 	fields = []
		# 	for df in frappe.get_meta("Employee").get("fields"):			
		# 		if df.fieldtype in fieldtype:
		# 			if df.fieldname not in not_allowed_field:
		# 				fields.append({"value": df.fieldname, "label": df.label})
		# 	return fields

		# elif frappe.session.user == "Administrator":
		# 	fields = []
		# 	for df in frappe.get_meta("Employee").get("fields"):			
		# 		if df.fieldtype in fieldtype:
		# 			if df.fieldname not in not_allowed_field:
		# 				fields.append({"value": df.fieldname, "label": df.label})
		# 	return fields

	else:
		frappe.throw("Please select Employee")

@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def role_wise_users(doctype, txt, searchfield, start, page_len, filters, as_dict=False):

    if filters.get('role')=='l1_manager':
        data = 'L1 Manager'
    else:
        data = 'L2 Manager'                            
    users = frappe.db.sql("""
                SELECT DISTINCT usr.name ,usr.full_name 
                FROM tabUser usr
                INNER JOIN `tabHas Role` role
                ON usr.name = role.parent
                where role.role = '{data}' AND role.parenttype='{parenttype}' AND usr.enabled = "1" AND usr.full_name like %(txt)s
                LIMIT %(start)s, %(page_len)s
            """.format(**{
                'key': searchfield,
                'mcond': get_match_cond(doctype),
                'role': filters.get('role'),
                'data':data,
                'parenttype': "User",	
            }), {
                        'txt': "%{}%".format(txt),
                        '_txt': txt.replace("%", ""),
                        'start': start,
                        'page_len': page_len
                            })


    return users