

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
            # "company": self.company,
            # "date_of_joining": ['<=', flt_date]
        }
        
        # if self.department:
        #     filters["department"] = self.department
        # if self.branch:
        #     filters["branch"] = self.branch
        # if self.designation:
        #     filters["designation"] = self.designation

        # if self.custom_joining_date:
        #     filters["date_of_joining"] = ['<=', self.custom_joining_date ]

        if self.department:
            filters["department"] = self.department
        if self.custom_branch:
            branch_list =[]
            for i in self.custom_branch:
                branch_list.append(i.branch_name)

            filters["branch"] = ["in",branch_list]
        if self.designation:
            filters["designation"] = self.designation

        if self.custom_joining_date:
            filters["date_of_joining"] = ['<=', self.custom_joining_date ]

        # print("......................filters................................................",filters)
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

    def get_appraisal_template_map(self):
        designations = frappe.get_all("Designation", fields=["name", "appraisal_template","custom_abbreviates"])
        appraisal_templates = frappe._dict()

        for entry in designations:
            abb = frappe.get_value("Abbreviates",entry.custom_abbreviates,'appraisal_template')
            appraisal_templates[entry.name] = abb
        return appraisal_templates

