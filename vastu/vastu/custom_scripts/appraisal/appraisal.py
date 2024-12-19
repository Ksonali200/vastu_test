import frappe
from hrms.hr.doctype.appraisal.appraisal import Appraisal
from frappe.utils import flt, get_link_to_form, now

class CustomAppraisal(Appraisal):
    
   
    def validate(self):
        super().validate()

        if not self.custom_functional_head:
            frappe.throw("Please Add Function Head")

        # calculate Avg
        if self.custom_competency_assessment1:
            for i in self.custom_competency_assessment1:

                if i.remark_by_functional_head and i.remark_by_functional_head != 0:
                    if i.remark_by_functional_head > 5:
                        frappe.throw("Rating by <b>Functional Head</b> must up to 5, Currently it is {0}".format(i.remark_by_functional_head))
                    else:
                        i.appraiser_rating = i.remark_by_functional_head

                
                elif i.remark_by_l2_manager and i.remark_by_l2_manager != 0:
                    if i.remark_by_l2_manager > 5:
                        frappe.throw("Rating by <b>L2 Manager</b>  must up to 5, Currently it is {0}".format(i.remark_by_l2_manager))
                    else:
                        i.appraiser_rating = i.remark_by_l2_manager

                elif i.remark_by_l1_manager and i.remark_by_l1_manager != 0:
                    if i.remark_by_l1_manager > 5:
                        frappe.throw("Rating by <b>L1 Manager</b>  must up to 5, Currently it is {0}".format(i.remark_by_l1_manager))
                    else:
                        i.appraiser_rating = i.remark_by_l1_manager         
        

        


        if self.custom_l2_manager == frappe.session.user:
            if self.custom_rating_by_l2_manager and self.custom_rating_by_l2_manager != 0:
                if self.custom_rating_by_l2_manager > 5:
                        frappe.throw("Final Rating by <b>L2 Manager</b>  must up to 5, Currently it is {0}".format(self.custom_rating_by_l2_manager))
                else:
                    self.final_score = self.custom_rating_by_l2_manager 


        if self.custom_functional_head == frappe.session.user:
            if self.custom_rating_by_function_head and self.custom_rating_by_function_head != 0:
                if self.custom_rating_by_function_head > 5:
                        frappe.throw("Final Rating by <b>Fonactional Head</b>  must up to 5, Currently it is {0}".format(self.custom_rating_by_function_head))
                else:
                    self.final_score = self.custom_rating_by_function_head 

    def calculate_self_appraisal_score(self):
        if self.custom_user_id == frappe.session.user:
            if self.self_ratings:
                lenth = len(self.self_ratings)
                ratings = 0
                for i in self.self_ratings:
                    ratings += i.rating

                avg = ratings/lenth
                if avg > 5:
                    frappe.throw("Rating by <b>Employee</b>  must up to 5, Currently it is {0}".format(round(avg,2)))

                self.self_score = flt(round(avg), self.precision("self_score"))
       
        if self.custom_l1_manager == frappe.session.user:      
            if self.self_ratings:
                lenth = len(self.self_ratings)
                ratings_l1 = 0
                for i in self.self_ratings:
                    ratings_l1 += i.custom_l1_manager_rating
                avg_l1 = ratings_l1/lenth    
                if avg_l1 > 5:
                    frappe.throw("Rating by <b>L1 Manager</b>  must up to 5, Currently it is {0}".format(round(avg_l1,2)))
                else:
                    self.self_score = round(avg_l1)       

    def calculate_final_score(self):
        final_score = (flt(self.total_score) + flt(self.avg_feedback_score) + flt(self.self_score)) / 3
        self.final_score = flt(round(final_score), self.precision("final_score"))  



    def calculate_total_score(self):
        pass
        # total_weightage, total, goal_score_percentage = 0, 0, 0

        # if self.rate_goals_manually:
        #     table = _("Goals")
        #     for entry in self.goals:
        #         if flt(entry.score) > 5:
        #             frappe.throw(_("Row {0}: Goal Score cannot be greater than 5").format(entry.idx))

        #         entry.score_earned = flt(entry.score) * flt(entry.per_weightage) / 100
        #         total += flt(entry.score_earned)
        #         total_weightage += flt(entry.per_weightage)

        # else:
        #     table = _("KRAs")
        #     for entry in self.appraisal_kra:
        #         goal_score_percentage += flt(entry.goal_score)
        #         total_weightage += flt(entry.per_weightage)

        #     self.goal_score_percentage = flt(goal_score_percentage, self.precision("goal_score_percentage"))
        #     # convert goal score percentage to total score out of 5
        #     total = flt(goal_score_percentage) / 20
        
        # if total_weightage and flt(total_weightage, 2) != 100.0:
        #     frappe.throw(
        #         _("Total weightage for all {0} must add up to 100. Currently, it is {1}%").format(
        #             table, total_weightage
        #         ),
        #         title=_("Incorrect Weightage Allocation"),
        #     )

        # self.total_score = flt(total, self.precision("total_score"))

    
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



    # @frappe.whitelist()
    # def fetch_questionnaire(self):
    #     self.custom_questionnaires = []
    #     survay_details=	[
    #                         'What according to you were your key achievements in the duration of the review period?',
    #                         'What factors, according to you helped in achieving your targets?',
    #                         'What factors do you think hindered your achievement of your goals / targets?',
    #                         'What factors according to you would help in meeting / exceeding your targets going forward ?  Are there any challenges that you forsee & what is the support that you seek?',
    #                         'How would you like your career to shape up in the next 1-2 years in the company?  Are you willing to take additional responsibility in your role & if yes what are these?'
    #                     ]

    #     for i in survay_details:
    #         self.append("custom_questionnaires",{
    #                                             'question': i,
    #                                             })

                                                


    # @frappe.whitelist()
    # def competency_assessment(self):
    #     self.custom_competency_assessment1 = []

    #     details =       [
    #                         'Quality of work',
    #                         'Attendance & Punctuality',
    #                         'Reliability/Dependability',
    #                         'Communication skills',
    #                         'Initiative & Flexibility',
    #                         'Cooperation & Teamwork'
    #                     ]

    #     defination =   [
    #                         'Work is completed accurately, efficiently and within deadlines with minimal supervision',
    #                         'Reports for work on time, provides advance notice of need for absence.',
    #                         'Consistently performs at a high level; manages time and workload effectively to meet responsibilities',
    #                         'Written and oral communications are clear, organized and effective; listens and comprehends well',
    #                         'Demonstrates initiative, often seeking out additional responsibility; identifies problems and solutions; thrives on new challenges and adjusts to unexpected changes',
    #                         'Respectful of colleagues when working with others and makes valuable contributions to help the group achieve its goals'
    #                     ]                

    #     for i in range(len(details)):
    #         self.append("custom_competency_assessment1",
    #                                                 {'competency' : details[i] ,'definition' : defination[i]})

        
