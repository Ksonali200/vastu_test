# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class BGV(Document):
	pass


@frappe.whitelist()
def map_employee_education_doc(employee):
	get_emp = frappe.get_doc('Employee', employee)

	get_bgv = frappe.get_doc('BGV',{'employee':employee})

	get_bgv.location = get_emp.branch

	if get_bgv.aadhar_authentication:
		pass
	else:
		aadhar_authentication = get_bgv.append('aadhar_authentication', {})
		aadhar_authentication.aadhar_number = get_emp.aadhar_number
		aadhar_authentication.employee = employee
		aadhar_authentication.dob_as_per_aadhar = get_emp.date_of_birth
		aadhar_authentication.name_as_per_aadhar = get_emp.name_as_per_aadhar


	if get_emp.education:
		if get_bgv.education_verification:
			pass
		else:
			for row in get_emp.education:
				new_ed = get_bgv.append('education_verification', {})
				new_ed.employee = employee
				new_ed.university = row.school_univ 
				new_ed.highest_qualification = row.level
				new_ed.passing_year = row.year_of_passing

	get_bgv.save(ignore_permissions=True)
	get_bgv.reload()
	frappe.db.commit()


@frappe.whitelist()
def map_employment_verification(employee):
	get_emp = frappe.get_doc('Employee', employee)

	get_bgv = frappe.get_doc('BGV',{'employee':employee})

	if get_emp.external_work_history:
		if get_bgv.employment_verification_table:
			pass
		else:
			for row in get_emp.external_work_history:
				new_ed = get_bgv.append('employment_verification_table', {})
				new_ed.employee = employee
				new_ed.establishment_name = row.company_name

			get_bgv.save(ignore_permissions=True)
			get_bgv.reload()
			frappe.db.commit()
