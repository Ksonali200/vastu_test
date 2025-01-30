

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
        
        # if self.department:
        #     filters["department"] = self.department
        # if self.branch:
        #     filters["branch"] = self.branch
        # if self.designation:
        #     filters["designation"] = self.designation

        # if self.custom_joining_date:
        #     filters["date_of_joining"] = ['<=', self.custom_joining_date ]

        # if self.department:
        #     filters["department"] = self.department
        
        if self.custom_department:
            department_list =[]
            for i in self.custom_department:
                department_list.append(i.department)

            filters["department"] = ["in",department_list]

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


    # @frappe.whitelist()
    # def set_employees(self):
    #     """Pull employees in appraisee list based on selected filters"""
    #     employees = self.get_employees_for_appraisal()
    #     appraisal_templates = self.get_appraisal_template_map()

    #     if employees:
    #         self.set("appraisees", [])
    #         template_missing = False

    #         for data in employees:
    #             if not appraisal_templates.get(data.designation):
    #                 template_missing = True
    #             emp_tem_list = frappe.get_all("Appraisal Template",filters={'custom_departments':data.department, 'custom_company':data.company, 'custom_abbreviates':data.abbreviates})
    #             emp_tem = emp_tem_list[0].name if len(emp_tem_list) > 0 else ''

    #             self.append(
    #                 "appraisees",
    #                 {
    #                     "employee": data.name,
    #                     "employee_name": data.employee_name,
    #                     "branch": data.branch,
    #                     "designation": data.designation,
    #                     "department": data.department,
    #                     # "appraisal_template": appraisal_templates.get(data.designation),
    #                     "appraisal_template": emp_tem,
    #                 },
    #             )

    #         if template_missing:
    #             self.show_missing_template_message()
    #     else:
    #         self.set("appraisees", [])
    #         frappe.msgprint(_("No employees found for the selected criteria"))

    #     return self

    # def get_employees_for_appraisal(self):
    #     filters = {
    #         "status": "Active",
    #         "company": self.company,
    #     }
    #     if self.department:
    #         filters["department"] = self.department
    #     if self.branch:
    #         filters["branch"] = self.branch
    #     if self.designation:
    #         filters["designation"] = self.designation

    #     employees = frappe.db.get_all(
    #         "Employee",
    #         filters=filters,
    #         fields=[
    #             "name",
    #             "employee_name",
    #             "branch",
    #             "designation",
    #             "department",
    #             "abbreviates",
    #             "company"
    #         ],
    #     )

    #     return employees




    # def get_appraisal_template_map(self):
    #     designations = frappe.get_all("Designation", fields=["name", "appraisal_template","custom_abbreviates"])
    #     appraisal_templates = frappe._dict()

    #     for entry in designations:
    #         abb = frappe.get_value("Abbreviates",entry.custom_abbreviates,'appraisal_template')
    #         appraisal_templates[entry.name] = abb
    #     return appraisal_templates



# @frappe.whitelist()
# def get_all_filters():
#     branches = frappe.get_all("Branch", filters={'status':'Active'},fields=["name"])

#     abbreviate = frappe.get_all("Abbreviates" ,fields=["abbreviates"])

#     department = frappe.get_all("Department" ,fields=["name"])

#     designation = frappe.get_all("Designation" ,fields=["designation_name"])
    
#     return branches, abbreviate, department ,designation
