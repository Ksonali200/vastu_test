import frappe
from hrms.hr.doctype.appraisal.appraisal import Appraisal
from frappe.utils import flt, get_link_to_form, now
from frappe.desk.reportview import get_match_cond

from hrms.hr.doctype.appraisal_cycle.appraisal_cycle import validate_active_appraisal_cycle
from hrms.hr.utils import validate_active_employee

class CustomAppraisal(Appraisal):
    def before_insert(self):
        print("kkkkkkkkkkkkkkkkkkkk")
        self.handle_kra_data()
   
    def validate(self):
        print("Validate")
        self.handle_kra_data()
        super().validate()
        try:
            if not self.status:
                self.status = "Draft"

            self.set_kra_evaluation_method()

            validate_active_employee(self.employee)
            validate_active_appraisal_cycle(self.appraisal_cycle)
            self.validate_duplicate()
            # self.validate_total_weightage("appraisal_kra", "KRAs")
            # self.validate_total_weightage("self_ratings", "Self Ratings")

            self.set_goal_score()
            self.calculate_self_appraisal_score()
            self.calculate_avg_feedback_score()
            self.calculate_final_score()

            if self.custom_l1_manager == frappe.session.user and self.workflow_state == 'Pending With L1':
                if self.custom_rating_by_l1_manager:
                    if flt(self.custom_rating_by_l1_manager) != 0:
                        if flt(self.custom_rating_by_l1_manager) > 5:
                            frappe.throw("Final Rating by <b>L1 Manager</b>  must up to 5, Currently it is {0}".format(self.custom_rating_by_l1_manager))
                        else:
                            self.custom_rating_by_l2_manager = self.custom_rating_by_l1_manager
                    else:
                        frappe.throw("Final Rating by <b>L1 Manager</b>  must up to 5, Currently it is {0}".format(self.custom_rating_by_l1_manager))


            if self.custom_l2_manager == frappe.session.user and self.workflow_state == 'Pending With L2':
                if self.custom_rating_by_l2_manager:
                    if flt(self.custom_rating_by_l2_manager) != 0:
                        self.custom_rating_by_function_head = self.custom_rating_by_l2_manager

            



            if not self.custom_functional_head:
                frappe.throw("Please Add Functionl Head")

            # calculate Avg
            if self.custom_competency_assessment1:

                for ii in self.custom_competency_assessment1:
                    if ii.remark_by_l1_manager:
                        if flt(ii.remark_by_l1_manager) != 0:
                            if flt(ii.remark_by_l1_manager) > 5:
                                frappe.throw("Rating by <b>L1 Manager</b>  must up to 5, Currently it is {0}".format(ii.remark_by_l1_manager))
                            else:
                                ii.appraiser_rating = flt(ii.remark_by_l1_manager)
                                self.custom_rating_by_l1_manager = flt(ii.remark_by_l1_manager)      
                        else:
                            frappe.throw("Rating by <b>L1 Manager</b>  must up to 5, Currently it is {0}".format(ii.remark_by_l1_manager))


                    # if i.remark_by_functional_head and i.remark_by_functional_head != 0:
                    #     if i.remark_by_functional_head > 5:
                    #         frappe.throw("Rating by <b>Functional Head</b> must up to 5, Currently it is {0}".format(i.remark_by_functional_head))
                    #     else:
                    #         i.appraiser_rating = i.remark_by_functional_head

                    
                    # elif i.remark_by_l2_manager and i.remark_by_l2_manager != 0:
                    #     if i.remark_by_l2_manager > 5:
                    #         frappe.throw("Rating by <b>L2 Manager</b>  must up to 5, Currently it is {0}".format(i.remark_by_l2_manager))
                    #     else:
                    #         i.appraiser_rating = i.remark_by_l2_manager


                    

            if self.custom_l2_manager == frappe.session.user and self.workflow_state == 'Pending With L2':
                if self.custom_rating_by_l2_manager and flt(self.custom_rating_by_l2_manager) != 0:
                    if flt(self.custom_rating_by_l2_manager) > 5:
                        frappe.throw("Final Rating by <b>L2 Manager</b>  must up to 5, Currently it is {0}".format(self.custom_rating_by_l2_manager))
                    else:
                        self.final_score = self.custom_rating_by_l2_manager
                else:
                    frappe.throw("Final Rating by <b>L2 Manager</b>  must up to 5, Currently it is {0}".format(self.custom_rating_by_l2_manager))


            if self.custom_functional_head == frappe.session.user and self.workflow_state == 'Pending With Functional Head':
                if self.custom_rating_by_function_head and flt(self.custom_rating_by_function_head) != 0:
                    if flt(self.custom_rating_by_function_head) > 5:
                        frappe.throw("Final Rating by <b>Functional Head</b>  must up to 5, Currently it is {0}".format(self.custom_rating_by_function_head))
                    else:
                        self.final_score = self.custom_rating_by_function_head 
                else:
                    frappe.throw("Final Rating by <b>Functional Head</b>  must up to 5, Currently it is {0}".format(self.custom_rating_by_function_head))
        except Exception as e:
            print(e)
    def handle_kra_data(self):
        # Handle Self Ratings (Employee Feedback Criteria)
        if self.self_ratings:
            for k in self.self_ratings:
                if k.custom_description:
                    desc = k.custom_description.strip()

                    existing = frappe.db.exists(
                        "Employee Feedback Criteria",
                        {"custom_description": desc}
                    )

                    if not existing:
                        new_feedback = frappe.get_doc({
                            "doctype": "Employee Feedback Criteria",
                            # let naming series generate the doc.name (CRA-####)
                            "criteria": desc[:100],   # keep short label if you still want it
                            "custom_description": desc
                        })
                        new_feedback.insert(ignore_permissions=True)

                        # Link child table to the new doc name (CRA-####)
                        k.criteria = new_feedback.name
                    else:
                        k.criteria = existing

        # Handle Appraisal KRA
        if self.appraisal_kra:
            for k in self.appraisal_kra:
                if k.custom_kra_data:
                    existing = frappe.db.exists("KRA", {"title": k.custom_kra_data})
                    if not existing:
                        new_kra = frappe.get_doc({
                            "doctype": "KRA",
                            "title": k.custom_kra_data
                        })
                        new_kra.insert(ignore_permissions=True)
                        k.kra = new_kra.name
                    else:
                        k.kra = existing

        # Handle Self Ratings → KRA and Measures Target
        if self.self_ratings:
            for m in self.self_ratings:
                if m.custom_kra_data:
                    existing = frappe.db.exists("KRA", {"title": m.custom_kra_data})
                    if not existing:
                        new_kra = frappe.get_doc({
                            "doctype": "KRA",
                            "title": m.custom_kra_data
                        })
                        new_kra.insert(ignore_permissions=True)
                        m.custom_kra_ = new_kra.name
                    else:
                        m.custom_kra_ = existing

                if m.custom_measures__target_data:
                    existing = frappe.db.exists(
                        "Employee Feedback Criteria",
                        {"custom_description": m.custom_measures__target_data}
                    )
                    if not existing:
                        new_target = frappe.get_doc({
                            "doctype": "Employee Feedback Criteria",
                            "criteria": m.custom_measures__target_data[:100],  # short label
                            "custom_description": m.custom_measures__target_data
                        })
                        new_target.insert(ignore_permissions=True)
                        m.criteria = new_target.name
                    else:
                        m.criteria = existing


    # def handle_kra_data(self):
    #     print("Run code")
    #     if self.self_ratings:
    #         for k in self.self_ratings:
    #             if k.custom_description:
    #                 desc = k.custom_description.strip()

    #                 existing = frappe.db.exists(
    #                     "Employee Feedback Criteria",
    #                     {"custom_description": desc}
    #                 )

    #                 if not existing:
    #                     count = frappe.db.count("Employee Feedback Criteria") + 1
    #                     new_name = str(count).zfill(3)
    #                     print("new_name",new_name)
    #                     new_feedback = frappe.get_doc({
    #                         "doctype": "Employee Feedback Criteria",
    #                         "criteria": new_name,
    #                         "custom_description": desc
    #                     })

    #                     new_feedback.insert(ignore_permissions=True)
    #                     frappe.db.commit()

    #                     print(f"Created new feedback criteria: {new_name}")
    #                     k.criteria = new_name
    #                 else:
    #                     print(f"Feedback Criteria already exists for description: {desc}")
    #                     # Optionally set the existing criteria name on the child table row
    #                     existing_doc = frappe.get_value(
    #                         "Employee Feedback Criteria",
    #                         {"custom_description": desc},
    #                         "criteria"
    #                     )
    #                     k.criteria = existing_doc


    #     if self.appraisal_kra:
    #         for k in self.appraisal_kra:
    #             if k.custom_kra_data:
    #                 kra_exists = frappe.db.exists("KRA", {"name": k.custom_kra_data})
    #                 if kra_exists:
    #                     frappe.logger().info(f"KRA '{k.custom_kra_data}' already exists.")
    #                 else:
    #                     new_kra = frappe.get_doc({
    #                         "doctype": "KRA",
    #                         "title": k.custom_kra_data
    #                     })
    #                     new_kra.insert(ignore_permissions=True)
    #                 k.kra = k.custom_kra_data

    #     if self.self_ratings:
    #         for m in self.self_ratings:
    #             if m.custom_kra_data:
    #                 kra_exists = frappe.db.exists("KRA", {"name": m.custom_kra_data})
    #                 if kra_exists:
    #                     frappe.logger().info(f"KRA '{m.custom_kra_data}' already exists.")
    #                 else:
    #                     new_kra = frappe.get_doc({
    #                         "doctype": "KRA",
    #                         "title": m.custom_kra_data
    #                     })
    #                     new_kra.insert(ignore_permissions=True)
    #                 m.custom_kra_ = m.custom_kra_data
        

    #             if m.custom_measures__target_data:
    #                 print("test")
    #                 target_exists = frappe.db.exists("Employee Feedback Criteria", {"name": m.custom_measures__target_data})
    #                 if target_exists:
    #                     print("exits")
    #                     frappe.logger().info(f"Feedback Criteria '{m.custom_measures__target_data}' already exists.")
    #                 else:
    #                     print("done")
    #                     new_target = frappe.get_doc({
    #                         "doctype": "Employee Feedback Criteria",
    #                         "criteria": m.custom_measures__target_data
                           
    #                     })
    #                     new_target.insert(ignore_permissions=True)
    #                 m.criteria = m.custom_measures__target_data
    #         self.save()
    #         frappe.db.commit()     

    def calculate_self_appraisal_score(self):
        if self.custom_user_id == frappe.session.user:
            if self.self_ratings:
                lenth = len(self.self_ratings)
                ratings = 0
                for i in self.self_ratings:
                    if i.custom_rating:
                        if int(i.custom_rating) < 1 or int(i.custom_rating) > 5:
                            frappe.throw("Rating by <b>Employee</b>  must up to 5, Currently it is {0}".format(i.custom_rating))
                        ratings += int(i.custom_rating) if i.custom_rating else 0
                avg = ratings/lenth
                if avg > 5:
                    frappe.throw("Rating by <b>Employee</b>  must up to 5, Currently it is {0}".format(round(avg,2)))
                self.self_score = (round(avg))

        if self.custom_l1_manager == frappe.session.user and self.workflow_state == 'Pending With L1':   
            if self.self_ratings:
                lenth = len(self.self_ratings)
                ratings_l1 = 0
                for i in self.self_ratings:
                    if i.custom_l1_manager:
                        if int(i.custom_l1_manager) < 1 or int(i.custom_l1_manager) > 5:
                            frappe.throw("Rating by <b>L1 Manager</b>  must up to 5, Currently it is {0}".format(i.custom_l1_manager))
                        ratings_l1 += int(i.custom_l1_manager) if i.custom_l1_manager else 0
                avg_l1 = ratings_l1/lenth
                if avg_l1 > 5:
                    
                    frappe.throw("Rating by <b>L1 Manager</b>  must up to 5, Currently it is {0}".format(round(avg_l1,2)))
                else:
                    self.self_score = round(avg_l1)   


    def calculate_final_score(self):
        final_score = (flt(self.total_score) + flt(self.avg_feedback_score) + flt(self.self_score)) / 3
        # final_score = 0 

        # if self.custom_rating_by_function_head and self.custom_rating_by_function_head != 0:
        #     final_score += self.custom_rating_by_function_head

        # elif self.custom_rating_by_l2_manager and self.custom_rating_by_l2_manager != 0:
        #     final_score += self.custom_rating_by_l2_manager
        self.final_score = flt(round(final_score)) 




    
    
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


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_employee_filtration(doctype, txt, searchfield, start, page_len, filters, as_dict=False):
    users = frappe.db.sql("""
                SELECT DISTINCT ta.employee , ta.employee_name
                FROM tabAppraisee ta
                where ta.parent ='{appraisal_cycle}'
                LIMIT %(start)s, %(page_len)s
            """.format(**{
                'key': searchfield,
                'mcond': get_match_cond(doctype),
                'appraisal_cycle': filters.get('appraisal_cycle'),
            }), {
                        'txt': "%{}%".format(txt),
                        '_txt': txt.replace("%", ""),
                        'start': start,
                        'page_len': page_len
                            })

    return users                        















































                                                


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

        
