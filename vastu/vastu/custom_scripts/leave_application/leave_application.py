import frappe
from frappe import _  # ✅ This fixes the NameError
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
    today
)
from hrms.hr.doctype.leave_application.leave_application import is_lwp
from hrms.hr.doctype.leave_application.leave_application import get_leave_balance_on
from hrms.hr.doctype.leave_application.leave_application import get_number_of_leave_days
from hrms.hr.doctype.leave_application.leave_application import get_holidays
import frappe
import datetime
from frappe.utils import get_datetime, getdate, date_diff, cint, flt
 

class CustomLeaveApplication(LeaveApplication):

    def validate_balance_leaves(self):
        if self.from_date and self.to_date:
            self.total_leave_days = get_number_of_leave_days(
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

                # if self.status != "Rejected" and (
                #     leave_balance_for_consumption < self.total_leave_days or not leave_balance_for_consumption
                # ):
                #     self.show_insufficient_balance_message(leave_balance_for_consumption)

    def show_insufficient_balance_message(self, leave_balance_for_consumption: float) -> None:
         
        alloc_on_from_date, alloc_on_to_date = self.get_allocation_based_on_application_dates()

        if frappe.db.get_value("Leave Type", self.leave_type, "allow_negative"):
            if leave_balance_for_consumption != self.leave_balance:
                msg = _("Insufficient leave balance for Leave Type {0} in this allocation.").format(
                    frappe.bold(self.leave_type)
                )
                msg += "<br><br>"
                msg += _(
                    "Actual balances aren't available because the leave application spans over different leave allocations. "
                    "You can still apply for leaves which would be compensated during the next allocation."
                )
            else:
                msg = _("Insufficient leave balance for Leave Type {0}.").format(
                    frappe.bold(self.leave_type)
                )

            frappe.throw(
                msg,
                exc=InsufficientLeaveBalanceError,
                title=_("Insufficient Balance")
            )
        else:
            frappe.throw(
                _("Insufficient leave balance for Leave Type {0}").format(frappe.bold(self.leave_type)),
                exc=InsufficientLeaveBalanceError,
                title=_("Insufficient Balance"),
            )               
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
        # filters["weekly_off"] = False

        holidays = frappe.get_all(
            "Holiday", fields=["description", "holiday_date"], filters=filters, order_by="holiday_date"
        )
        return [cstr(h.holiday_date) for h in holidays]


    def update_attendance(self):
        try:
            if self.status != "Approved":
                return

            holiday_dates = []
            if not frappe.db.get_value("Leave Type", self.leave_type, "include_holiday"):
                # holiday_dates = get_holiday_dates_for_employee(self.employee, self.from_date, self.to_date)
                holiday_dates = self.get_holiday_date_list()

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



def validate_special_leaves(doc, method):
    """Ensure max days for Paternity and Bereavement Leave per employee"""
    leave_limits = {
        "Paternity Leave": 3,
        "Bereavement Leave": 5,
    }

    if doc.leave_type in leave_limits:
        max_allowed = leave_limits[doc.leave_type]

        existing_days = frappe.db.sql(
            """
            SELECT SUM(total_leave_days) as total
            FROM `tabLeave Application`
            WHERE employee = %s
                AND leave_type = %s
                AND docstatus = 1
                AND name != %s
            """,
            (doc.employee, doc.leave_type, doc.name),
            as_dict=True,
        )[0].total or 0

        total_with_current = flt(existing_days) + flt(doc.total_leave_days)

        if total_with_current > max_allowed:
            frappe.throw(
                    f"{doc.leave_type} cannot exceed {max_allowed} days in total. "
                    f"Already taken: {existing_days}, Requested: {doc.total_leave_days}."
                )


def bereavement_leave_validate(doc, method):
    if doc.leave_type == "Bereavement Leave" and doc.custom_relation in ["Father", "Mother", "Spouse"]:
        leave_docs = frappe.get_all(
            "Leave Application",
            filters={
                "employee": doc.employee,
                "leave_type": "Bereavement Leave",
                "workflow_state": "Submitted",
                "custom_relation": doc.custom_relation
            }
        )
        if leave_docs:
            frappe.throw(f"Bereavement leave can only be applied once for {doc.custom_relation}.")


def validate(doc, method):
    print("******************************************")
    validate_floating_leaves(doc)
    # validate_leave_quota(doc)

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



# Floating Holiday  
def validate_floating_leaves(doc):
    if doc.leave_type == "Floating Holiday":
        if type(doc.from_date) != str:
            from_dates = doc.from_date
        else:
            from_dates = datetime.datetime.strptime(doc.from_date, "%Y-%m-%d").date()
        
        if type(doc.to_date) != str:
            to_dates = doc.to_date
        else:
            to_dates = datetime.datetime.strptime(doc.to_date, "%Y-%m-%d").date()
        dates =[]
        for i in doc.custom_floating_leaves:
            if i.date == from_dates and i.date == to_dates:
                dates.append(i.date)
        if len(dates) == 0:
            # frappe.throw("You are not Eligible to select {0} for <b>Floating Holiday</b>".format(from_dates))
            frappe.throw("Please Enter a valid Date.")  


def after_insert(doc, method):
    if doc.leave_type in ["Wellness Leave"]:
        doc.db_set('workflow_state' , "Submitted")
        doc.db_set('status' , "Approved")
        doc.on_submit()
        doc.db_set('docstatus', 1)
        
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
def get_holidays(employee, from_date, to_date, holiday_list=None):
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
    return holidays
    

@frappe.whitelist()
def run_sandwich_check_for_test_employee():
    employee = "HR-EMP-00015"  # Replace with a valid employee ID
    holiday_list = "Maharashtra Holiday List 2025"  # Replace with correct holiday list
    start_date = datetime(2025, 6, 16)
    end_date = datetime(2025, 7, 15 )


    check_sandwich_for_employee(employee, holiday_list, start_date, end_date)

@frappe.whitelist(allow_guest=True)
def check_and_apply_sandwich_leave():
    from datetime import datetime
    from frappe.utils import today, getdate
    from dateutil.relativedelta import relativedelta

    # Convert frappe's today() string → date object
    today_date = getdate(today())

    # Handle previous month safely (works for January too)
    start_date = datetime(today_date.year, today_date.month, 16) - relativedelta(months=1)
    end_date = datetime(today_date.year, today_date.month, 15)
    
    # start_date = datetime(2025, 6, 16)
    # end_date = datetime(2025, 7, 15 )

    employees = frappe.get_all("Employee", filters={"status": ["in", ["Active", "Resigned"]]}, fields=["name", "company", "holiday_list", "status"])

    for emp in employees:
        check_sandwich_for_employee(emp.name, emp.holiday_list, start_date, end_date)

@frappe.whitelist()
def check_and_apply_sandwich_leave_enque():
	frappe.enqueue(method="vastu.vastu.custom_scripts.leave_application.leave_application.check_and_apply_sandwich_leave",queue='long',timeout=30000,is_async=True)


# def check_sandwich_for_employee(employee, holiday_list, start_date, end_date):
#     from datetime import timedelta

#     # Step 1: Fetch holidays
#     holidays = frappe.get_all("Holiday", filters={
#         "parent": holiday_list,
#         "holiday_date": ["between", [start_date, end_date]]
#     }, pluck="holiday_date")
#     holidays = set([getdate(h) for h in holidays])
#     print("holidays : ", holidays)
#     # Step 2: Fetch attendance
#     attendance = frappe.get_all("Attendance", filters={
#         "employee": employee,
#         "attendance_date": ["between", [start_date, end_date]]
#     }, fields=["attendance_date", "status"])
#     att_map = {getdate(a["attendance_date"]): a["status"] for a in attendance}
#     print("att_map : ", att_map)


#     # Step 3: Create date range
#     dates = []
#     current = start_date
#     while current <= end_date:
#         dates.append(getdate(current))
#         current += timedelta(days=1)

#     frappe.log_error("🟢 Sandwich Debug Start", f"Employee: {employee}\nHolidays: {sorted(holidays)}\nAttendance: {att_map}")

#     i = 0
#     while i < len(dates):
#         curr_day = dates[i]

#         if curr_day in holidays and curr_day not in att_map:
#             sandwich_block = []
#             j = i

#             # Build block of continuous holidays
#             while j < len(dates) and dates[j] in holidays and dates[j] not in att_map:
#                 sandwich_block.append(dates[j])
#                 j += 1

#             prev_day = dates[i - 1] if i > 0 else None
#             next_day = dates[j] if j < len(dates) else None

#             prev_status = att_map.get(prev_day) if prev_day else None
#             next_status = att_map.get(next_day) if next_day else None

#             frappe.log_error("🔍 Sandwich Block Found", 
#                 f"Block: {sandwich_block}\n"
#                 f"Prev Day: {prev_day} - {prev_status}\n"
#                 f"Next Day: {next_day} - {next_status}"
#             )

#             if prev_status in ["On Leave", "Absent"] and next_status in ["On Leave", "Absent"]:
#                 for leave_date in sandwich_block:
#                     leave_type = get_valid_leave_type(employee, leave_date)
#                     try:
#                         create_leave_application(employee, leave_date, leave_type)
#                         frappe.log_error("✅ Sandwich Leave Created", f"{leave_date} - {leave_type}")
#                     except Exception as e:
#                         frappe.log_error("❌ Sandwich Creation Error", f"{leave_date} - {str(e)}")
#             else:
#                 frappe.log_error("⛔ Not a Sandwich Block", f"Rejected Block: {sandwich_block}")

#             i = j
#         else:
#             i += 1

#     frappe.log_error("✅ Sandwich Debug Done", f"Employee: {employee}")

def check_sandwich_for_employee(employee, holiday_list, start_date, end_date):
    from datetime import timedelta

    # Step 1: Fetch holidays
    holidays = frappe.get_all("Holiday", filters={
        "parent": holiday_list,
        "holiday_date": ["between", [start_date, end_date]]
    }, pluck="holiday_date")
    holidays = set([getdate(h) for h in holidays])

    # Step 2: Fetch leave applications
    leave_apps = frappe.get_all("Leave Application",
        filters={
            "employee": employee,
            "from_date": ["<=", end_date],
            "to_date": [">=", start_date],
            "docstatus": 1  # submitted
        },
        fields=["from_date", "to_date", "leave_type"]
    )

    # Build a date-status map from leave applications
    leave_map = {}
    for leave in leave_apps:
        leave_from = getdate(leave["from_date"])
        leave_to = getdate(leave["to_date"])
        leave_dates = [leave_from + timedelta(days=i) for i in range((leave_to - leave_from).days + 1)]
        for date in leave_dates:
            leave_map[date] = "On Leave"

    # Step 3: Create date range
    dates = []
    current = start_date
    while current <= end_date:
        dates.append(getdate(current))
        current += timedelta(days=1)

    # frappe.log_error("🟢 Sandwich Debug Start", f"Employee: {employee}\nHolidays: {sorted(holidays)}\nLeave Map: {leave_map}")

    i = 0
    while i < len(dates):
        curr_day = dates[i]

        if curr_day in holidays and curr_day not in leave_map:
            sandwich_block = []
            j = i

            while j < len(dates) and dates[j] in holidays and dates[j] not in leave_map:
                sandwich_block.append(dates[j])
                j += 1

            prev_day = dates[i - 1] if i > 0 else None
            next_day = dates[j] if j < len(dates) else None

            prev_status = leave_map.get(prev_day) if prev_day else None
            next_status = leave_map.get(next_day) if next_day else None

            frappe.log_error("🔍 Sandwich Block Found",
                f"Block: {sandwich_block}\n"
                f"Prev Day: {prev_day} - {prev_status}\n"
                f"Next Day: {next_day} - {next_status}"
            )

            if prev_status == "On Leave" and next_status == "On Leave":
                for leave_date in sandwich_block:
                    leave_type = get_valid_leave_type(employee, leave_date)
                    try:
                        create_leave_application(employee, leave_date, leave_type)
                        frappe.log_error("✅ Sandwich Leave Created", f"{leave_date} - {leave_type}")
                    except Exception as e:
                        frappe.log_error("❌ Sandwich Creation Error", f"{leave_date} - {str(e)}")
            else:
                frappe.log_error("⛔ Not a Sandwich Block", f"Rejected Block: {sandwich_block}")

            i = j
        else:
            i += 1

    # frappe.log_error("✅ Sandwich Debug Done", f"Employee: {employee}")



def get_valid_leave_type(employee, date):
    employment_type = frappe.db.get_value("Employee", employee, "confirmation_status")
    if employment_type == "Confirmed":
        return "Privilege Leave for Confirmed Employees"
    elif employment_type == "On Probation":
        return "Privilege Leave for Employees on Probation"

# def get_actual_leave_balance(employee, leave_type, as_of_date):
#     balance = frappe.db.sql("""
#         SELECT SUM(CASE transaction_type
#             WHEN 'Leave Allocation' THEN leaves
#             WHEN 'Leave Encashment' THEN -leaves
#             WHEN 'Leave Application' THEN -leaves
#             ELSE 0 END
#         ) AS balance
#         FROM `tabLeave Ledger Entry`
#         WHERE employee = %s
#         AND leave_type = %s
#         AND to_date <= %s
#         AND docstatus = 1
#     """, (employee, leave_type, as_of_date), as_dict=1)[0]

#     return balance.balance or 0



def create_leave_application(employee, date, leave_type):
    existing = frappe.db.exists("Leave Application", {
        "employee": employee,
        "from_date": date,
        "to_date": date,
        "leave_type": leave_type,
        "docstatus": 1  # Submitted
    })

    if existing:
        # frappe.log_error("ℹ️ Leave Already Exists", f"{employee} on {date} for {leave_type}")
        return
    
    # no_total_leave_days = get_number_of_leave_days(employee, leave_type, date, date)
    # actual_balance = get_actual_leave_balance(employee, leave_type, getdate(date))

    try:
        doc = frappe.new_doc("Leave Application")
        emp_doc = frappe.get_doc("Employee", employee)
        doc.employee = employee
        doc.employee_name = emp_doc.employee_name
        doc.company = emp_doc.company
        doc.custom_user_id = emp_doc.user_id
        doc.posting_date = getdate()
        doc.leave_approver = emp_doc.l1_manager or frappe.session.user
        doc.custom_l1_manager = emp_doc.l1_manager
        doc.custom_l2_manager = emp_doc.l2_manager
        doc.custom_hr_manager = emp_doc.hr_manager
        doc.from_date = date
        doc.to_date = date
        doc.status = "Approved"
        doc.leave_type = leave_type
        # doc.leave_balance = actual_balance
        doc.description = "Auto-created via System as per Linked Leave Policy"
        # doc.total_leave_days = no_total_leave_days
        # doc.validate_balance_leaves()
        # doc.flags.ignore_validate = True
        doc.save(ignore_permissions=True)
        doc.submit()
        frappe.db.commit()
    except Exception as e:
        frappe.log_error(f"❌ Failed to create leave for {employee} on {date}: {str(e)}", "Sandwich Leave Error")

class InsufficientLeaveBalanceError(frappe.ValidationError):
	pass


def allocate_bereavement_leave():
    leave_type = "Bereavement Leave"
    allocation_days = 5
    today = getdate(nowdate())
    current_year = today.year

    if not frappe.db.exists("Leave Type", leave_type):
        frappe.log_error("Bereavement Leave type not found", "Scheduler Error")
        return

    # Get all active employees
    employees = frappe.get_all("Employee", filters={
        "status": "Active"
    }, fields=["name", "employee_name", "company", "creation", "date_of_joining"])

    for emp in employees:
        if not emp.date_of_joining:
            frappe.logger().warning(f"No date_of_joining for {emp.name}")
            continue

        doj = getdate(emp.date_of_joining)

        # Determine from_date based on joining year
        if doj.year == current_year:
            from_date = doj
        else:
            from_date = datetime(current_year, 1, 1).date()

        to_date = datetime(current_year, 12, 31).date()

        # Check for any overlapping leave allocations
        overlapping_allocations = frappe.get_all("Leave Allocation", filters={
            "employee": emp.name,
            "leave_type": leave_type,
            "docstatus": 1  # Only check submitted allocations
        }, fields=["from_date", "to_date", "name"])

        has_overlap = False
        for alloc in overlapping_allocations:
            alloc_from = getdate(alloc.from_date)
            alloc_to = getdate(alloc.to_date)
            if (from_date <= alloc_to and to_date >= alloc_from):
                frappe.logger().info(f"Skipping {emp.name} due to overlap with allocation {alloc.name}")
                has_overlap = True
                break

        if has_overlap:
            continue

        try:
            leave_allocation = frappe.new_doc("Leave Allocation")
            leave_allocation.employee = emp.name
            leave_allocation.employee_name = emp.employee_name
            leave_allocation.leave_type = leave_type
            leave_allocation.from_date = from_date
            leave_allocation.to_date = to_date
            leave_allocation.new_leaves_allocated = allocation_days
            leave_allocation.company = emp.company
            leave_allocation.save()
            leave_allocation.submit()
            frappe.logger().info(f"Bereavement Leave allocated to {emp.name}")
        except Exception:
            frappe.log_error(frappe.get_traceback(), f"Failed for {emp.name}")


@frappe.whitelist()
def allocate_bereavement_leave_enque():
	frappe.enqueue(method="vastu.vastu.scheduler.allocate_bereavement_leave",queue='long',timeout=30000,is_async=True)


# import frappe
# from frappe.utils import getdate, nowdate
# from dateutil.relativedelta import relativedelta


# @frappe.whitelist()
# def validate_leave_quota(doc, method=None):
#     print("================================================")
#     employee = frappe.get_doc("Employee", doc.employee)

    
#     leave_type = doc.leave_type
#     current_year = getdate(nowdate()).year
#     start_of_year = getdate(f"{current_year}-01-01")
#     end_of_year = getdate(f"{current_year}-12-31")

     
#     joining_date = getdate(employee.date_of_joining)
#     confirmation_date = getdate(employee.final_confirmation_date or joining_date)
#     confirmation_status = employee.confirmation_status   

     
#     if confirmation_status == "Confirmed":
#         effective_date = max(confirmation_date, start_of_year)
#         monthly_leave = 2.5
#         max_carry_forward = 5
#     else:
#         effective_date = max(joining_date, start_of_year)
#         monthly_leave = 1.0
#         max_carry_forward = 0

     
#     months_remaining = ((end_of_year.year - effective_date.year) * 12 +
#                         (end_of_year.month - effective_date.month) + 1)
#     prorated_quota = months_remaining * monthly_leave

   
#     carry_forward = get_carry_forward_leaves(employee.name, leave_type, current_year - 1)
#     carry_forward = min(carry_forward, max_carry_forward)

#     total_quota = prorated_quota + carry_forward

    
#     leaves_taken = frappe.db.sql("""
#         SELECT SUM(total_leave_days) FROM `tabLeave Application`
#         WHERE employee = %s AND leave_type = %s
#         AND docstatus = 1 AND from_date >= %s AND to_date <= %s AND name != %s
#     """, (employee.name, leave_type, start_of_year, end_of_year, doc.name))[0][0] or 0

     
#     total_applied = leaves_taken + doc.total_leave_days

    
#     if total_applied > total_quota:
#         frappe.throw(
#             f"You are exceeding your annual leave quota!\n\n"
#             f"Allowed Quota: {total_quota} days\n"
#             f"Already Taken: {leaves_taken} days\n"
#             f"Current Application: {doc.total_leave_days} days\n"
#             f"Total Requested: {total_applied} days"
#         )


# def get_carry_forward_leaves(employee, leave_type, previous_year):
#     from_date = getdate(f"{previous_year}-01-01")
#     to_date = getdate(f"{previous_year}-12-31")

#     allocated = frappe.db.sql("""
#         SELECT SUM(total_leaves_allocated) FROM `tabLeave Allocation`
#         WHERE employee = %s AND leave_type = %s
#         AND from_date >= %s AND to_date <= %s AND docstatus = 1
#     """, (employee, leave_type, from_date, to_date))[0][0] or 0

#     taken = frappe.db.sql("""
#         SELECT SUM(total_leave_days) FROM `tabLeave Application`
#         WHERE employee = %s AND leave_type = %s
#         AND from_date >= %s AND to_date <= %s AND docstatus = 1
#     """, (employee, leave_type, from_date, to_date))[0][0] or 0

#     return max(0, allocated - taken)


import frappe
from frappe.utils import getdate
from datetime import date, timedelta

@frappe.whitelist()
def get_remaining_privilege_leave(employee, from_date, to_date):
    try:
        current_year = getdate(from_date).year
        start_of_year = date(current_year, 1, 1)
        end_of_year = date(current_year, 12, 31)

        emp = frappe.get_doc("Employee", employee)
        entity_transfer = emp.entity_date_of_joining
        full_name = emp.employee_name

        old_emp_id = None
        if entity_transfer:
            old_emp = frappe.get_all(
                "Employee",
                filters={"employee_name": full_name},
                order_by="creation asc",
                fields=["name"],
                limit=1
            )
            if old_emp:
                old_emp_id = old_emp[0].name

        # ===== Opening Balance =====
        if entity_transfer and getdate(entity_transfer).year == current_year and old_emp_id:
            opening_balance = get_opening_balance(old_emp_id, start_of_year, end_of_year)
        else:
            opening_balance = get_opening_balance(employee, start_of_year, end_of_year)

        # ===== YTD Entitlement =====
        ytd_entitlement = get_ytd_entitlement(
            doj= getdate(emp.date_of_joining), #getdate(entity_transfer) if entity_transfer else 
            confirmation_status=emp.confirmation_status,
            confirmation_date=getdate(emp.final_confirmation_date) if emp.final_confirmation_date else None
        )

        annual_quota = opening_balance + ytd_entitlement

        # ===== Leaves Already Taken =====
        taken_leaves_new = get_actual_taken_leaves(employee, start_of_year, end_of_year)
        taken_leaves_old = 0

        if old_emp_id:
            taken_leaves_old = get_actual_taken_leaves(old_emp_id, start_of_year, end_of_year)

        remaining = max(annual_quota - (taken_leaves_new + taken_leaves_old), 0)

        return {
            "remaining": remaining,
            "annual_quota": annual_quota,
            "taken": taken_leaves_old + taken_leaves_new
        }

    except Exception:
        frappe.log_error(frappe.get_traceback(), "Error in get_remaining_privilege_leave")
        raise

def get_opening_balance(employee, start_date, end_date):
    """
    Return opening balance of carried forward leaves 
    for a given employee within a date range.
    
    Args:
        employee (str): Employee ID.
        start_date (date/datetime): Range start date.
        end_date (date/datetime): Range end date.
    
    Returns:
        float: Opening balance (carried forward leaves).
    """
    res = frappe.db.sql("""
        SELECT SUM(leaves) AS carry_forwarded
        FROM `tabLeave Ledger Entry`
        WHERE employee = %(employee)s
        AND leave_type IN (
            'Privilege Leave for Confirmed Employees',
            'Privilege Leave for Employees on Probation'
        )
        AND is_carry_forward = 1
        AND docstatus = 1
        AND from_date <= %(end_date)s
        AND to_date >= %(start_date)s
    """, {
        "employee": employee,
        "start_date": start_date,
        "end_date": end_date
    }, as_dict=True)

    opening_balance = res[0].carry_forwarded if res and res[0].carry_forwarded else 0
    return opening_balance

def get_ytd_entitlement(doj, confirmation_status, confirmation_date=None):
    today = date.today()
    current_year = today.year
    total_leaves = 0

    # Case 1: Joined this year + on probation
    if doj and doj.year == current_year and confirmation_status in ["On Probation", "Probation extended"]:
        start_month = doj.month + 1
        if start_month <= 12:
            total_leaves = (12 - start_month + 1) * 1

    # Case 2: Confirmed this year
    elif confirmation_status == "Confirmed" and confirmation_date and confirmation_date.year == current_year:
        confirm_month = confirmation_date.month
        total_leaves += confirm_month * 1
        if confirm_month < 12:
            total_leaves += (12 - confirm_month) * 2.5

    # Case 3: Confirmed before this year
    elif confirmation_status == "Confirmed" and confirmation_date and confirmation_date.year < current_year:
        total_leaves = 2.5 * 12

    # Case 4: On probation from previous year
    elif confirmation_status in ["On Probation", "Probation extended"]:
        total_leaves = 12 * 1

    return total_leaves

def get_actual_taken_leaves(employee, start_date, end_date):
    leave_apps = frappe.db.get_all(
        "Leave Application",
        filters={
            "docstatus": 1,
            "employee": employee,
            "leave_type": ["in", [
                "Privilege Leave for Confirmed Employees",
                "Privilege Leave for Employees on Probation"
            ]],
            "from_date": ["<=", end_date],
            "to_date": [">=", start_date],
        },
        fields=["from_date", "to_date", "half_day", "half_day_date"]
    )

    actual_leave_days = 0
    holidays = get_holidays(employee, start_date, end_date)

    for leave in leave_apps:
        from_dt = max(getdate(leave.from_date), start_date)
        to_dt = min(getdate(leave.to_date), end_date)

        day = from_dt
        while day <= to_dt:
            if day in holidays:
                day += timedelta(days=1)
                continue

            if leave.half_day and getdate(leave.half_day_date) == day:
                actual_leave_days += 0.5
            else:
                actual_leave_days += 1

            day += timedelta(days=1)

    return actual_leave_days

def get_holidays(employee, start_date, end_date):
    holiday_list = frappe.db.get_value("Employee", employee, "holiday_list")
    if not holiday_list:
        holiday_list = frappe.db.get_value(
            "Company",
            frappe.db.get_value("Employee", employee, "company"),
            "default_holiday_list"
        )

    if not holiday_list:
        return set()

    holiday_dates = frappe.db.get_all(
        "Holiday",
        filters={
            "parent": holiday_list,
            "holiday_date": ["between", [start_date, end_date]]
        },
        pluck="holiday_date"
    )
    return set(getdate(h) for h in holiday_dates)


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
    from frappe.utils import get_datetime, getdate, date_diff, cint, flt
    
    try:
        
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

         
        leave_type_doc = frappe.get_doc("Leave Type", leave_type)
        include_holiday = leave_type_doc.include_holiday
        custom_datetime = leave_type_doc.custom_date_time_include_holiday 

         
        if not holiday_list:
            emp = frappe.get_value("Employee", employee, "holiday_list")
            holiday_list = emp

        holidays = frappe.get_all(
            "Holiday",
            filters={
                "parent": holiday_list,
                "holiday_date": ["between", [from_date, to_date]]
            },
            fields=["holiday_date"]
        )
        holiday_dates = [getdate(h.holiday_date) for h in holidays]
        print("Fetched Holidays:", holiday_dates)

       
        if not include_holiday:
             
            number_of_days -= len(holiday_dates)
        
        else:
            
            if custom_datetime:
                valid_holidays = [
                    d for d in holiday_dates if get_datetime(d) < get_datetime(custom_datetime)
                ]
                number_of_days -= len(valid_holidays)

        print("Final number_of_days:", number_of_days)
        return number_of_days

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "get_number_of_leave_days error")
        
        return 0
