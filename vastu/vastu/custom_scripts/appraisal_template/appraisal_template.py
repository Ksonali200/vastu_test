import frappe
from frappe.utils import flt
from frappe import _
from hrms.mixins.appraisal import AppraisalMixin

from  hrms.hr.utils import validate_active_employee
from frappe.model.document import Document
import hrms


# class CustomAppraisalTemplate(AppraisalMixin):

def validate_total_weightage(self, table_name: str, table_label: str) -> None:
    print("3333.............---------------------------------------")
    if not self.get(table_name):
        return

    total_weightage = sum(flt(d.per_weightage) for d in self.get(table_name))

    # if flt(total_weightage, 2) != 100.0:
    # 	frappe.throw(
    # 		_("Total weightage for all {0} must add up to 100. Currently, it is {1}%").format(
    # 			frappe.bold(_(table_label)), total_weightage
    # 		),
    # 		title=_("Incorrect Weightage Allocation"),
    # 	)

AppraisalMixin.validate_total_weightage = validate_total_weightage


def custom_validate_active_employee(employee, method=None):
    print("----------------------------1111")
    if isinstance(employee, dict | Document):
        employee = employee.get("employee")

    # if employee and frappe.db.get_value("Employee", employee, "status") == "Inactive":
    # 	frappe.throw(
    # 		_("Transactions cannot be created for an Inactive Employee {0}.").format(
    # 			get_link_to_form("Employee", employee)
    # 		),
    # 		InactiveEmployeeStatusError,
    # 	)

hrms.hr.utils.validate_active_employee = custom_validate_active_employee