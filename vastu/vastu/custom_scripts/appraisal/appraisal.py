import frappe
from hrms.hr.doctype.appraisal.appraisal import Appraisal

class CustomAppraisal(Appraisal):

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

