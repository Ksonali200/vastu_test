
from dataclasses import fields
import frappe
from frappe.model.document import Document
from frappe.utils import add_days,nowdate
from frappe.model.mapper import get_mapped_doc
from datetime import date, timedelta, datetime

@frappe.whitelist()
def create_employee_terminations(source_name, target_doc=None):	
    def set_missing_values(source, target):
        employee_doc = frappe.get_doc("Employee",source.employee)
        if employee_doc:
            target.offer_date = employee_doc.get('scheduled_confirmation_date')
            target.branch = employee_doc.get('branch')
            target.designation = employee_doc.get('designation')
            target.parent_designation = employee_doc.get('parent_designation')
            target.personal_email = employee_doc.get('personal_email')
            target.company_email = employee_doc.get('company_email')
            
        
    doclist = get_mapped_doc("Employee Absconding",
        source_name,{
            "Employee Absconding": {
                "doctype": "Employee Termination",
                "field_map": {
                    "employee": "employee",
                },
            }
        },
        target_doc,
        set_missing_values,
        ignore_permissions=True)
    return doclist



def check_absent_employee(X_date=None):
    if X_date:
        current_date = X_date
    else:
        current_date = date.today().isoformat()


        
    if type(current_date) == str:
        current_date = datetime.strptime(current_date, '%Y-%m-%d').date()



    print(",,,,,,,,current_date,,,,,,,,,,",current_date)
    print(",,,,,,,,current_date,,,,,,,,,,",type(current_date))
    print(",,,,,,,,date........................,,,,,,,,,",type(date))

    start_before = (current_date - timedelta(days=1)).isoformat()
    end_before = (current_date - timedelta(days=3)).isoformat()
    
    end_before_1 = datetime.strptime(end_before, '%Y-%m-%d').date()

    emp_list= frappe.get_all("Employee" , filters={'status':'Active'})
    print(emp_list,"..............emp_list......................................................................................")
    for i in emp_list:
        emp_doc= frappe.get_doc("Employee", i.name)

        attendance_list = frappe.get_all("Attendance", filters={'employee': emp_doc.name ,'attendance_date' :['between', [end_before, start_before]]})
        if len(attendance_list) >= 3:

        
            # role_user = ["manjeetkhatri008@gmail.com"]
            role_user = []
            print("......................Role User.......................",role_user)

            user_list = frappe.get_all('User')
            print("...................... user_list.......................",user_list)

            for i in user_list:
                print("............................iiiiiiiiiiiii",i)
                if i.name != 'Administrator':

                    if "HR User" in frappe.get_roles(i.name) or "HR Manager" in frappe.get_roles(i.name):
                        role_user.append(i.name)
            msg = """"""
            msg += """
                <p> I hope this message finds you well. It has been observed that <b> {0} </b> were absent from last Three Days without any leave approval.</p>

                <p> Please find attached Termination Letter </p>

                <p>Regards,<br>
                {1} Team</p> """.format(emp_doc.employee_name, emp_doc.company )
            
            
            frappe.sendmail(recipients=role_user,
                        sender = 'anjukakran999@gmail.com',
                        message=msg,
                        subject = "Notification: Employee Absent",
                        now=True,
                        )
