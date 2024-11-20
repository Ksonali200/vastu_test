import frappe
from frappe.utils import flt
from hrms.hr.doctype.employee_performance_feedback.employee_performance_feedback import EmployeePerformanceFeedback

class CustomEmployeePerformanceFeedback(EmployeePerformanceFeedback):
    def set_total_score(self):
        total = 0
        for entry in self.feedback_ratings:
            score = flt(entry.rating) * 5 * flt(entry.per_weightage / 100)
            total += flt(score)

        self.total_score = flt(round(total), self.precision("total_score"))
    

