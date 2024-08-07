import frappe
# from datetime import date
from datetime import datetime

def validate(doc, method):
    if doc.workflow_state == "Submitted":
        doc.db_set("status", "Approved")

    if doc.workflow_state == "Rejected by L2":
        doc.db_set("status", "Rejected")

   
    #Nagative Leave Balance
    total_days_leave =[]
    
    leave_app_list = frappe.get_all("Leave Application", filters={'status':"Approved" , 'employee': doc.employee, 'name': ["!=", doc.name] })
    for i in leave_app_list:
        leave_app_doc = frappe.get_doc("Leave Application" , i.name)
        total_days_leave.append(leave_app_doc.total_leave_days)
    Sum = sum(total_days_leave)
 
    leave_type = frappe.get_doc("Leave Type" , doc.leave_type)
    max_leave_allocate = leave_type.max_leaves_allowed
    # print("..max_leave...",max_leave_allocate)
    # print("..sum...",Sum)
    # print(".....total_leave_days...",doc.total_leave_days)
    # and leave_type.is_carry_forward == 1
    if doc.leave_type == "Privilege Leave for Confirmed Employees" and leave_type.allow_negative == 1:
        if max_leave_allocate < Sum + doc.total_leave_days:
            frappe.throw("........Leave Exceed..........")
       
            
           
           
        
           

               
                
             
                       
   


    
    
    
        
    