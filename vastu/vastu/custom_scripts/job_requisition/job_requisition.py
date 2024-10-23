import frappe
from hrms.hr.doctype.job_requisition.job_requisition import *

class JobRequisition(Document):
	def validate(self):
		self.set_time_to_fill()

	def set_time_to_fill(self):
		if self.status == "Filled" and self.completed_on:
			self.time_to_fill = time_diff_in_seconds(self.completed_on, self.posting_date)



def validate(doc,method):
	branch_doc = frappe.get_doc("Branch" , doc.location)
	for i in branch_doc.custom_entity_manager:
		doc.custom_zonal_branch_manager = i.manager
		doc.custom_zonal_branch_manager_name = i.manager_name
		doc.custom_zonal_branch_manager_id = i.company_email

	
	job_requested = frappe.get_doc("Employee" , doc.requested_by)
	if job_requested.user_id:
		user_ids = frappe.get_doc("User" , job_requested.user_id)
		doc.custom_requested_by_email = user_ids.email

	if doc.workflow_state == "Approved":
		doc.status = "Open & Approved"

	if doc.workflow_state == "Rejected":
		doc.status = "Rejected"	


@frappe.whitelist()
def get_emp_from_user(user):
	empList = frappe.get_all("Employee", filters={"user_id": user})
	if empList:
		return empList[0].name



    
    