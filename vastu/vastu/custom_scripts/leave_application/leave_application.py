import frappe
# from datetime import date
from datetime import datetime
from datetime import datetime
from hrms.hr.doctype.leave_application.leave_application import LeaveApplication
from datetime import datetime,timedelta


class CustomLeaveApplication(LeaveApplication):

    def notify(self, args): 
        pass
        # args = frappe._dict(args)
        # # args -> message, message_to, subject
        # if cint(self.follow_via_email):
        #     contact = args.message_to
        #     if not isinstance(contact, list):
        #         if not args.notify == "employee":
        #             contact = frappe.get_doc("User", contact).email or contact

        #     sender = dict()
        #     sender["email"] = frappe.get_doc("User", frappe.session.user).email
        #     sender["full_name"] = get_fullname(sender["email"])

        #     try:
        #         frappe.sendmail(
        #             recipients=contact,
        #             sender=sender["email"],
        #             subject=args.subject,
        #             message=args.message,
        #         )
        #         frappe.msgprint(_("Email sent to {0}").format(contact))
        #     except frappe.OutgoingEmailError:
        #         pass


def validate(doc, method):
    print(".................workflow_state...........",doc.workflow_state)
    validate_floating_leaves(doc)

    if doc.workflow_state == "Submitted":
        doc.db_set("status", "Approved")

    if doc.workflow_state == "Rejected by L2":
        doc.db_set("status", "Rejected")

    usr_roles = frappe.get_roles(frappe.session.user)
    if "HR Manager" not in usr_roles:
        if doc.leave_type == 'Sabbatical':
            frappe.throw("You are not Eligilble for <b>{0} Leave </b> Submit".format(doc.leave_type))





    # if doc.custom_hr_manager == frappe.session.user:
    #     if doc.leave_type != 'Sabbatical':
    #         frappe.throw("You are not Eligilble for <b>{0} Leave </b> Submit".format(doc.leave_type))

    # if doc.custom_user_id == frappe.session.user:
    #     if doc.leave_type == 'Sabbatical':
    #         frappe.throw("You are not Eligilble for <b>{0} Leave </b> Submit".format(doc.leave_type))

    # if doc.custom_l1_manager == frappe.session.user:
    #     if doc.leave_type == 'Sabbatical':
    #         frappe.throw("You are not Eligilble for <b>{0} Leave </b> Submit".format(doc.leave_type))

    # if doc.custom_l2_manager == frappe.session.user:
    #     if doc.leave_type == 'Sabbatical':
    #         frappe.throw("You are not Eligilble for <b>{0} Leave </b> Submit".format(doc.leave_type))


    #Nagative Leave Balance

   

    total_days_leave =[]
    
    leave_app_list = frappe.get_all("Leave Application", filters={'status':"Approved" , 'employee': doc.employee, 'name': ["!=", doc.name] })
    for i in leave_app_list:
        leave_app_doc = frappe.get_doc("Leave Application" , i.name)
        total_days_leave.append(leave_app_doc.total_leave_days)
    Sum = sum(total_days_leave)

    leave_type = frappe.get_doc("Leave Type" , doc.leave_type)
    max_leave_allocate = leave_type.max_leaves_allowed
    
    if doc.leave_type == "Privilege Leave for Confirmed Employees" and leave_type.allow_negative == 1:
        if leave_type.is_carry_forward == 1:
            today_date = datetime.today()

            first_date_of_year = datetime(today_date.year, 1, 1)

            last_date_of_year = datetime(today_date.year, 12, 31)

            leave_allocation = frappe.get_all("Leave Allocation", filters={'employee': doc.employee, 'leave_type':'Privilege Leave for Confirmed Employees', "from_date": ["between",[first_date_of_year, last_date_of_year]], "to_date": ["between",[first_date_of_year, last_date_of_year]]})
            unused_leave = 0
            for i in leave_allocation:
                leave_allocation_doc = frappe.get_doc("Leave Allocation", i.name)
                unused_leave += leave_allocation_doc.unused_leaves
            if max_leave_allocate + unused_leave < Sum + doc.total_leave_days:
                frappe.throw("Not Sufficient Leave Balance")
        else:    
            if max_leave_allocate < Sum + doc.total_leave_days:
                frappe.throw("Not Sufficient Leave Balance")
    
def validate_floating_leaves(doc):
    if doc.leave_type == "Floating Leaves":
        from_dates = datetime.strptime(doc.from_date, "%Y-%m-%d").date()
        to_dates = datetime.strptime(doc.to_date, "%Y-%m-%d").date()
        dates =[]
        for i in doc.custom_floating_leaves:
            if i.date == from_dates and i.date == to_dates:
                dates.append(i.date)
        if len(dates) == 0:
            frappe.throw("You are not Eligible to select {0} for <b>Floating Leaves</b>".format(from_dates))    




def after_insert(doc, method):
    # if doc.leave_type == "Wellness Leave":
    if doc.leave_type in ["Wellness Leave","Floating Leaves"]:
        doc.db_set('workflow_state' , "Submitted")
        doc.db_set('status' , "Approved")
        doc.on_submit()
        
    emp_doc = frappe.get_doc("Employee", doc.employee)
    if emp_doc.hr_manager == frappe.session.user and doc.custom_user_id != doc.custom_hr_manager:
        doc.workflow_state = "Submitted"
        doc.docstatus = 1  
        doc.save()
           
        
           
@frappe.whitelist()
def fetch_floating_leaves(leave_type):
    leave_doc = frappe.get_doc('Leave Type', leave_type)
    return leave_doc
               
                
             
                       
   


    
    
    
        
    