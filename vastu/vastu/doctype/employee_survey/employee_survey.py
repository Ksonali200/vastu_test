# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class EmployeeSurvey(Document):
	@frappe.whitelist()
	def fetch_employee_survey_details(self):
		self.employee_survey_details = []

		survay_details=	[
							'The interview process was smooth and well managed.',
							'The Role Expectations were clearly explained by the interviewer.',
							'I understand the Vastu Culture, Values and the Growth story.',
							'I received clear and detailed communication about Vastu Onboarding process.',
							'My Manager welcomed me to his / her team and made me feel comfortable.',
							'My Manager clearly shared what he expected out of me (Role Expectation).',
							'I got all the tools required to do my job in time example (Knowledge about Pulse, ID Card, Visiting Card, Laptop - as per eligibility in Company Policy).',
							'My team members were supportive and made me feel welcomed.',
							'The Online Induction (Pre-recorded) was very helpful in understanding about the organization, its policies & processes.',
							'The weekly HR Induction (Live Session) is a good way to understand Vastu.',
							'I am very confident that I will perform well at Vastu.',
							'I have clarity on my compensation and benefits (Monthly salary, Performance Pay / Incentive, mediclaim/accident/Life insurance).',
							'Any other feedback you would like to Share ?'
						]

		for i in survay_details:
			self.append("employee_survey_details",{
			'questiona': i,
			})
















