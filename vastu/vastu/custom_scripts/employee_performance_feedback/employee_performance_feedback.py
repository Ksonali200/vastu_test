import frappe
from frappe.utils import flt
from hrms.hr.doctype.employee_performance_feedback.employee_performance_feedback import EmployeePerformanceFeedback

class CustomEmployeePerformanceFeedback(EmployeePerformanceFeedback):

    # def set_total_score(self):
    #     total = 0
    #     for entry in self.feedback_ratings:
    #         score = flt(entry.rating) * 5 * flt(entry.per_weightage / 100)
    #         total += flt(score)

    #     self.total_score = flt(round(total), self.precision("total_score"))


    @frappe.whitelist()
    def set_feedback_criteria(self):
        if not self.appraisal:
            return

        template = frappe.db.get_value("Appraisal", self.appraisal, "appraisal_template")
        template = frappe.get_doc("Appraisal Template", template)

        self.set("feedback_ratings", [])
        for entry in template.rating_criteria:
            self.append(
                "feedback_ratings",
                {
                    "custom_kra_": entry.custom_kra_,
                    "criteria": entry.criteria,
                    "per_weightage": entry.per_weightage,
                },
            )

        return self 

