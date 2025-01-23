import frappe
import datetime
# from datetime import date
# from datetime import datetime
from hrms.hr.doctype.leave_application.leave_application import LeaveApplication
from datetime import timedelta
from erpnext.setup.doctype.employee.employee import get_holiday_list_for_employee
from erpnext.buying.doctype.supplier_scorecard.supplier_scorecard import daterange
import json
from frappe.utils import (
	add_days,
	cint,
	cstr,
	date_diff,
	flt,
	formatdate,
	get_fullname,
	get_link_to_form,
	getdate,
	nowdate,
)
from hrms.hr.doctype.leave_application.leave_application import is_lwp
from hrms.hr.doctype.leave_application.leave_application import get_leave_balance_on
class CustomLeaveApplication(LeaveApplication):

    def validate_balance_leaves(self):
        if self.from_date and self.to_date:
            self.total_leave_days = custom_get_number_of_leave_days(
                self.employee,
                self.leave_type,
                self.from_date,
                self.to_date,
                self.half_day,
                self.half_day_date,
            )

            if self.total_leave_days <= 0:
                frappe.throw(
                    _(
                        "The day(s) on which you are applying for leave are holidays. You need not apply for leave."
                    )
                )

            if not is_lwp(self.leave_type):
                leave_balance = get_leave_balance_on(
                    self.employee,
                    self.leave_type,
                    self.from_date,
                    self.to_date,
                    consider_all_leaves_in_the_allocation_period=True,
                    for_consumption=True,
                )
                self.leave_balance = leave_balance.get("leave_balance")
                leave_balance_for_consumption = leave_balance.get("leave_balance_for_consumption")

                if self.status != "Rejected" and (
                    leave_balance_for_consumption < self.total_leave_days or not leave_balance_for_consumption
                ):
                    self.show_insufficient_balance_message(leave_balance_for_consumption)

                    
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

    def validate_attendance(self):
        attendance = frappe.db.sql(
            """select name from `tabAttendance` where employee = %s and (attendance_date between %s and %s)
                    and status = 'Present' and docstatus = 1""",
            (self.employee, self.from_date, self.to_date),
        )

        # if attendance:
        #     frappe.throw(
        #         _("Attendance for employee {0} is already marked for this day").format(self.employee),
        #         AttendanceAlreadyMarkedError,
        #     )

    def get_holiday_date_list(self):
        print("...........22,,,.....")
        x_holiday_list =  []
        data = frappe.get_all("Version", filters={'ref_doctype': 'Employee', 'docname': self.employee}, fields=["*"])
        for i in data:
            chg_data = i.get("data")
            chg_data = json.loads(chg_data)
            if 'changed' in chg_data:
                x_data = chg_data.get("changed")
                if x_data:
                    for x in x_data:
                        for xx in x:
                            if "holiday_list" == xx:
                                x_holiday_list.append(x)
        
        x_holiday_list = [item for sublist in x_holiday_list for item in sublist]
        if len(x_holiday_list)== 0:
            holiday_list = get_holiday_list_for_employee(self.employee)
            x_holiday_list.append(holiday_list)

        # if not holiday_list:
        # 	return []

        filters = {"parent": ['in', x_holiday_list], "holiday_date": ("between", [self.from_date, self.to_date])}

        # if only_non_weekly:
        filters["weekly_off"] = False

        holidays = frappe.get_all(
            "Holiday", fields=["description", "holiday_date"], filters=filters, order_by="holiday_date"
        )
        return [cstr(h.holiday_date) for h in holidays]


    def update_attendance(self):
        print(".......1......")
        try:
            if self.status != "Approved":
                return

            holiday_dates = []
            if not frappe.db.get_value("Leave Type", self.leave_type, "include_holiday"):
                # holiday_dates = get_holiday_dates_for_employee(self.employee, self.from_date, self.to_date)
                holiday_dates = self.get_holiday_date_list()
            print("............holiday_dates................",holiday_dates)
            for dt in daterange(getdate(self.from_date), getdate(self.to_date)):
                date = dt.strftime("%Y-%m-%d")
                attendance_name = frappe.db.exists(
                    "Attendance", dict(employee=self.employee, attendance_date=date, docstatus=("!=", 2))
                )

                # don't mark attendance for holidays
                # if leave type does not include holidays within leaves as leaves
                if date in holiday_dates:
                    if attendance_name:
                        # cancel and delete existing attendance for holidays
                        attendance = frappe.get_doc("Attendance", attendance_name)
                        attendance.flags.ignore_permissions = True
                        if attendance.docstatus == 1:
                            attendance.cancel()
                        frappe.delete_doc("Attendance", attendance_name, force=1)
                    continue

                self.create_or_update_attendance(attendance_name, date)
        except Exception as e:
            print(e)








def validate(doc, method):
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


    #.........................Nagative Leave Balance............................
    # total_days_leave =[]
    # leave_app_list = frappe.get_all("Leave Application", filters={'status':"Approved" , 'employee': doc.employee, 'name': ["!=", doc.name] })
    # for i in leave_app_list:
    #     leave_app_doc = frappe.get_doc("Leave Application" , i.name)
    #     total_days_leave.append(leave_app_doc.total_leave_days)
    # Sum = sum(total_days_leave)

    # leave_type = frappe.get_doc("Leave Type" , doc.leave_type)
    # max_leave_allocate = leave_type.max_leaves_allowed
    
    # if doc.leave_type == "Privilege Leave for Confirmed Employees" and leave_type.allow_negative == 1:
    #     if leave_type.is_carry_forward == 1:
    #         today_date = datetime.today()

    #         first_date_of_year = datetime(today_date.year, 1, 1)

    #         last_date_of_year = datetime(today_date.year, 12, 31)

    #         leave_allocation = frappe.get_all("Leave Allocation", filters={'employee': doc.employee, 'leave_type':'Privilege Leave for Confirmed Employees', "from_date": ["between",[first_date_of_year, last_date_of_year]], "to_date": ["between",[first_date_of_year, last_date_of_year]]})
    #         unused_leave = 0
    #         for i in leave_allocation:
    #             leave_allocation_doc = frappe.get_doc("Leave Allocation", i.name)
    #             unused_leave += leave_allocation_doc.unused_leaves
    #         if max_leave_allocate + unused_leave < Sum + doc.total_leave_days:
    #             frappe.throw("Not Sufficient Leave Balance")
    #     else:    
    #         if max_leave_allocate < Sum + doc.total_leave_days:
    #             frappe.throw("Not Sufficient Leave Balance")

# Floating Leaves    
def validate_floating_leaves(doc):
    if doc.leave_type == "Floating Leaves":
        from_dates = datetime.datetime.strptime(doc.from_date, "%Y-%m-%d").date()
        to_dates = datetime.datetime.strptime(doc.to_date, "%Y-%m-%d").date()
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
               
@frappe.whitelist()
def custom_get_number_of_leave_days(
    employee: str,
    leave_type: str,
    from_date: datetime.date,
    to_date: datetime.date,
    half_day: int | str | None = None,
    half_day_date: datetime.date | str | None = None,
    holiday_list: str | None = None,
) -> float:
    """Returns number of leave days between 2 dates after considering half day and holidays
    (Based on the include_holiday setting in Leave Type)"""
    number_of_days = 0
    if cint(half_day) == 1:
        if getdate(from_date) == getdate(to_date):
            number_of_days = 0.5
        elif half_day_date and getdate(from_date) <= getdate(half_day_date) <= getdate(to_date):
            number_of_days = date_diff(to_date, from_date) + 0.5
        else:
            number_of_days = date_diff(to_date, from_date) + 1
    else:
        number_of_days = date_diff(to_date, from_date) + 1

    if not frappe.db.get_value("Leave Type", leave_type, "include_holiday"):
        number_of_days = flt(number_of_days) - flt(
            get_holidays(employee, from_date, to_date, holiday_list=holiday_list)
        )
    return number_of_days



@frappe.whitelist()
def get_holidays(employee, from_date, to_date, holiday_list=None):
    print(">>>>>>>>>>>>>>>>>>>>>>>>>>lllllllllllllll")
    """get holidays between two dates for the given employee"""
    if not holiday_list:
        holiday_list = get_holiday_list_for_employee(employee)

    x_holiday_list =  []
    data = frappe.get_all("Version", filters={'ref_doctype': 'Employee', 'docname': employee}, fields=["*"])
    for i in data:
        chg_data = i.get("data")
        chg_data = json.loads(chg_data)
        if 'changed' in chg_data:
            x_data = chg_data.get("changed")
            if x_data:
                for x in x_data:
                    for xx in x:
                        if "holiday_list" == xx:
                            x_holiday_list.append(x)
    print(".....................22222........................")
    x_holiday_list = [item for sublist in x_holiday_list for item in sublist]
    if len(x_holiday_list)== 0:
        holiday_list = get_holiday_list_for_employee(employee)
        x_holiday_list.append(holiday_list)

    holidays = frappe.db.sql(
        """select count(distinct holiday_date) from `tabHoliday` h1, `tabHoliday List` h2
        where h1.parent = h2.name and h1.holiday_date between %s and %s
        and h2.name in %s""",
        (from_date, to_date, tuple(x_holiday_list)),
    )[0][0]
    print(".................",holidays)
    return holidays
    
    
    
        
    