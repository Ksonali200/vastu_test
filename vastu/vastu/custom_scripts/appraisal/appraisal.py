import frappe
from hrms.hr.doctype.appraisal.appraisal import Appraisal

class CustomAppraisal(Appraisal):

    def validate(self):
        if not self.custom_questionnaires:
            frappe.throw("Please Click Fetch Questionnaire for Question")

        if not self.custom_competency_assessment1:
            frappe.throw("Please Click Competency Assessment for Question")   

        # calculate Avg
        if self.custom_competency_assessment1:
            for i in self.custom_competency_assessment1:
                remark = i.remark_by_l1_manager + i.remark_by_l2_manager + i.remark_by_functional_head
                avg = round((remark)/3)
                i.appraiser_rating = avg
                


    @frappe.whitelist()
    def fetch_questionnaire(self):
        self.custom_questionnaires = []
        survay_details=	[
                            'What according to you were your key achievements in the duration of the review period?',
                            'What factors, according to you helped in achieving your targets?',
                            'What factors do you think hindered your achievement of your goals / targets?',
                            'What factors according to you would help in meeting / exceeding your targets going forward ?  Are there any challenges that you forsee & what is the support that you seek?',
                            'How would you like your career to shape up in the next 1-2 years in the company?  Are you willing to take additional responsibility in your role & if yes what are these?'
                        ]

        for i in survay_details:
            self.append("custom_questionnaires",{
                                                'question': i,
                                                })

                                                


    @frappe.whitelist()
    def competency_assessment(self):
        self.custom_competency_assessment1 = []

        details =       [
                            'Quality of work',
                            'Attendance & Punctuality',
                            'Reliability/Dependability',
                            'Communication skills',
                            'Initiative & Flexibility',
                            'Cooperation & Teamwork'
                        ]

        defination =   [
                            'Work is completed accurately, efficiently and within deadlines with minimal supervision',
                            'Reports for work on time, provides advance notice of need for absence.',
                            'Consistently performs at a high level; manages time and workload effectively to meet responsibilities',
                            'Written and oral communications are clear, organized and effective; listens and comprehends well',
                            'Demonstrates initiative, often seeking out additional responsibility; identifies problems and solutions; thrives on new challenges and adjusts to unexpected changes',
                            'Respectful of colleagues when working with others and makes valuable contributions to help the group achieve its goals'
                        ]                

        for i in range(len(details)):
            self.append("custom_competency_assessment1",
                                                    {'competency' : details[i] ,'definition' : defination[i]})

        

    @frappe.whitelist()
    def set_kras_and_rating_criteria(self):
        if not self.appraisal_template:
            return

        self.set("appraisal_kra", [])
        self.set("self_ratings", [])
        self.set("goals", [])

        template = frappe.get_doc("Appraisal Template", self.appraisal_template)

        for entry in template.goals:
            table_name = "goals" if self.rate_goals_manually else "appraisal_kra"

            self.append(
                table_name,
                {
                    "kra": entry.key_result_area,
                    "per_weightage": entry.per_weightage,
                },
            )

        for entry in template.rating_criteria:
            self.append(
                "self_ratings",
                {
                    "criteria": entry.criteria,
                    "custom_kra_": entry.custom_kra_,
                    "per_weightage": entry.per_weightage,
                },
            )

        return self

