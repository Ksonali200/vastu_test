

import frappe
from hrms.hr.doctype.appraisal_cycle.appraisal_cycle import AppraisalCycle
from datetime import datetime


class CustomAppraisalCycle(AppraisalCycle):

    def get_employees_for_appraisal(self):

        current_date = datetime.now()
        current_year = current_date.year
        # flt_date = str(current_year)+'-11-10'


        filters = {
            "status": ['in', ["Active","Resigned"]],
            "company": self.company,
            # "date_of_joining": ['<=', flt_date]
        }
        if self.department:
            filters["department"] = self.department
        if self.branch:
            filters["branch"] = self.branch
        if self.designation:
            filters["designation"] = self.designation

        if self.custom_joining_date:
            filters["date_of_joining"] = ['<=', self.custom_joining_date ]

        employees = frappe.db.get_all(
            "Employee",
            filters=filters,
            fields=[
                "name",
                "employee_name",
                "branch",
                "designation",
                "department",
            ],
        )

        return employees
