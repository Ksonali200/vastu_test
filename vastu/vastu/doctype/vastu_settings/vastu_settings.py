# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from datetime import date, timedelta, datetime
# import pandas as pd
# from frappe.utils.data import today

class VastuSettings(Document):

	@frappe.whitelist()
	def l1_manager(self):
		emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
		for i in emp_list:
			emp_doc = frappe.get_doc("Employee", i.name)
			ignore_permissions= True
			if emp_doc.l1_manager:
				employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": emp_doc.name, "user":emp_doc.l1_manager})
				if not employee_user_permission_exists:
					doc = frappe.get_doc(
						dict(
							doctype="User Permission",
							user=emp_doc.l1_manager,
							allow="Employee",
							for_value=emp_doc.name,
							is_default=0,
							applicable_for=None,
							apply_to_all_doctypes=1,
							hide_descendants=0,
						)).insert(ignore_permissions=ignore_permissions)
		self.db_set("date1", frappe.utils.now())	
		frappe.msgprint("Succsessfully")


	@frappe.whitelist()
	def l2_manager(self):
		emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
		for i in emp_list:
			emp_doc = frappe.get_doc("Employee", i.name)
			ignore_permissions= True
			if emp_doc.l2_manager:
				employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": emp_doc.name, "user":emp_doc.l2_manager})
				if not employee_user_permission_exists:
					doc = frappe.get_doc(
						dict(
							doctype="User Permission",
							user=emp_doc.l2_manager,
							allow="Employee",
							for_value=emp_doc.name,
							is_default=0,
							applicable_for=None,
							apply_to_all_doctypes=1,
							hide_descendants=0,
						)).insert(ignore_permissions=ignore_permissions)				
		self.db_set("date2", frappe.utils.now())
		frappe.msgprint("Succsessfully")


	@frappe.whitelist()
	def hr_manager(self):
		emp_list = frappe.get_all("Employee", filters={"status": ["in",["Active", "Resigned"]]})
		for i in emp_list:
			emp_doc = frappe.get_doc("Employee", i.name)
			ignore_permissions= True
			if emp_doc.hr_manager:
				employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": emp_doc.name, "user":emp_doc.hr_manager})
				if not employee_user_permission_exists:
					doc = frappe.get_doc(
						dict(
							doctype="User Permission",
							user=emp_doc.hr_manager,
							allow="Employee",
							for_value=emp_doc.name,
							is_default=0,
							applicable_for=None,
							apply_to_all_doctypes=1,
							hide_descendants=0,
						)).insert(ignore_permissions=ignore_permissions)				
		self.db_set("date3", frappe.utils.now())
		frappe.msgprint("Succsessfully")	

# Role permission 	
	# @frappe.whitelist()
	# def exeute_upload_process(self):
	# 	if not self.upload_role_file:
	# 		return
	# 	url = frappe.utils.get_url()
	# 	# url = "http://localhost:8000/"
	# 	data = pd.read_csv(url+self.upload_role_file)

	# 	df = pd.DataFrame(data)

	# 	for i, row in df.iterrows():
	# 		x = None
	# 		if frappe.db.exists("Custom DocPerm",{"parent": row["Reference Document Type"], "role": row["Role"]}):
	# 			x = frappe.get_doc("Custom DocPerm",{"parent": row["Reference Document Type"], "role": row["Role"]})
	# 			print(x)
	# 		else:
	# 			x = frappe.new_doc("Custom DocPerm")
			
	# 		x.amend = row["Amend"]
	# 		x.cancel = row["Cancel"]
	# 		x.create = row["Create"]
	# 		x.delete = row["Delete"]
	# 		x.email = row["Email"]
	# 		x.export = row["Export"]
	# 		x.if_owner = row["If user is the owner"]
	# 		# x.import = row["Import"]
	# 		x.__setattr__('import', row["Import"] )
	# 		x.parent = row["Reference Document Type"]
	# 		x.permimportlevel = row["Amend"]
	# 		x.print = row["Print"]
	# 		x.read = row["Read"]
	# 		x.report = row["Report"]
	# 		x.role = row["Role"]
	# 		x.set_user_permissions = row["Set User Permissions"]
	# 		x.share = row["Share"]
	# 		x.submit = row["Submit"]
	# 		x.write = row["Write"]
	# 		x.select = row["Select"]

	# 		x.save()
	# 		# print(x.name, x.__getattribute__('import'))
	# 	self.db_set("last_executed_time", frappe.utils.now())
	# 	frappe.db.commit()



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












	