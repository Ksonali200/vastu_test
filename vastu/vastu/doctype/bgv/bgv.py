# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import sys
from frappe.model.naming import make_autoname


class BGV(Document):

	def autoname(self):
		prefix = "BGV_"+self.employee+".#"
		x = make_autoname(prefix)[0:-1]
		self.name = x


	# sys.setrecursionlimit(10**6)
	def after_insert(self):
		if self.employee:
			self.map_docs()
		else:
			pass

	def map_docs(self):
		get_emp = frappe.get_doc('Employee', self.employee)

		#get_bgv = frappe.get_doc('BGV',{'employee':employee})

		self.location = get_emp.branch

	
		if self.aadhar_authentication:
			pass
		else:
			aadhar_authentication = self.append('aadhar_authentication', {})
			aadhar_authentication.aadhar_number = get_emp.aadhar_number
			aadhar_authentication.employee = self.employee
			aadhar_authentication.dob_as_per_aadhar = get_emp.date_of_birth
			aadhar_authentication.name_as_per_aadhar = get_emp.name_as_per_aadhar


		if get_emp.education:
			if self.education_verification:
				pass
			else:
				for row in get_emp.education:
					new_ed = self.append('education_verification', {})
					new_ed.employee = self.employee
					new_ed.university = row.school_univ 
					new_ed.highest_qualification = row.level
					new_ed.passing_year = row.year_of_passing
		else:
			pass

		if get_emp.external_work_history:
			if self.employment_verification_table:
				pass
			else:
				for row in get_emp.external_work_history:
					new_ed = self.append('employment_verification_table', {})
					new_ed.employee = self.employee
					new_ed.establishment_name = row.company_name
		else:
			pass

		self.save(ignore_permissions=True)
		frappe.db.commit()

