import frappe
from datetime import date
from datetime import datetime

def validate(doc, method):
    if doc.workflow_state == "Submitted":
        doc.db_set("status", "Approved")

    if doc.workflow_state == "Rejected by L2":
        doc.db_set("status", "Rejected")

    # nagative Leave 
    from_date = datetime.strptime(doc.from_date, '%Y-%m-%d').date()
    to_date = datetime.strptime(doc.to_date, '%Y-%m-%d').date()
    total_days = from_date - to_date 
    day = abs(total_days.days)

    total_days_leave =[]
    
    leave_app_list = frappe.get_all("Leave Application", filters={'status':"Approved" , 'employee': doc.employee})
    for i in leave_app_list:
        leave_app_doc = frappe.get_doc("Leave Application" , i.name)
        total_days_leave.append(leave_app_doc.total_leave_days)
    Sum = sum(total_days_leave)
    if doc.leave_type == "Privilege Leave for Confirmed Employees":
        leave_type = frappe.get_doc("Leave Type" , doc.leave_type)
        max_leave_allocate = leave_type.max_leaves_allowed
        if leave_type.allow_negative == 1:
            if max_leave_allocate < Sum:
                frappe.throw("........Leave Exceed..........")

               
                
                
                       
        # print(".....",max_leave_allocate)
   


    
    
    
        
    