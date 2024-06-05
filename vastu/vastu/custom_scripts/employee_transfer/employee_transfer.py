import frappe
from hrms.hr.doctype.employee_transfer.employee_transfer import EmployeeTransfer
from hrms.hr.utils import update_employee_work_history

class CustomEmployeeTransfer(EmployeeTransfer):

    def on_submit(self):
        employee = frappe.get_doc("Employee", self.employee)
        if self.create_new_employee_id:
            new_employee = frappe.copy_doc(employee)
            new_employee.name = None
            new_employee.employee_number = None
            new_employee = update_employee_work_history(
                new_employee, self.transfer_details, date=self.transfer_date
            )
            if self.new_company and self.company != self.new_company:
                new_employee.internal_work_history = []
                new_employee.date_of_joining = self.transfer_date
                new_employee.company = self.new_company
                
            # move user_id to new employee before insert
            if employee.user_id and not self.validate_user_in_details():
                new_employee.user_id = employee.user_id
                employee.db_set("user_id", "")
            new_employee.insert()
            self.db_set("new_employee_id", new_employee.name)
            # relieve the old employee
            employee.db_set("relieving_date", self.transfer_date)
            employee.db_set("status", "Left")
        else:
            employee = update_employee_work_history(
                employee, self.transfer_details, date=self.transfer_date
            )
            if self.new_company and self.company != self.new_company:
                employee.company = self.new_company
                # employee.date_of_joining = self.transfer_date
                employee.entity_date_of_joining = self.transfer_date
            employee.save()
    # def on_submit(doc,method):
    #     # pass
    #     # print("...................Submit")

    #     emp_doc=frappe.get_doc("Employee" , doc.employee)

    #     doj = emp_doc.date_of_joining
    #     # print("........emp_doc...........",emp_doc)
    #     emp_doc.db_set('entity_date_of_joining',doc.transfer_date)
    #     emp_doc.db_set('date_of_joining',doj)
    #     # frappe.db.commit()
    #     # # emp_doc.entity_date_of_joining = doc.transfer_date
    #     # print(".................date.......",emp_doc.entity_date_of_joining)
    #     # # emp_doc.save()