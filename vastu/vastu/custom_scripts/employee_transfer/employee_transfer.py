import frappe
from hrms.hr.doctype.employee_transfer.employee_transfer import EmployeeTransfer
from hrms.hr.utils import update_employee_work_history
from frappe.utils import cint, flt, today, now
from frappe.desk.reportview import get_match_cond
from frappe.model.naming import make_autoname

class CustomEmployeeTransfer(EmployeeTransfer):

    def on_submit(self):
        employee = frappe.get_doc("Employee", self.employee)

        if self.create_new_employee_id:
            new_employee = frappe.copy_doc(employee)
            new_employee.name = self.new_employee_id
            new_employee.employee_number = None

            # Update work history
            new_employee = update_employee_work_history(
                new_employee, self.transfer_details, date=self.transfer_date
            )

            # Handle company change
            if self.new_company and self.company != self.new_company:
                new_employee.internal_work_history = []
                new_employee.date_of_joining = self.transfer_date
                new_employee.company = self.new_company

            # Assign new user_id from HR input
            if self.custom_new_company_email:
                # Create new User if not exists
                if not frappe.db.exists("User", self.custom_new_company_email):
                    new_user = frappe.new_doc("User")
                    new_user.update({
                        "email": self.custom_new_company_email,
                        "first_name": new_employee.employee_name,
                        "send_welcome_email": 0
                    })
                    new_user.append("roles", {"role": "Employee"})
                    new_user.flags.ignore_permissions = True
                    new_user.insert(ignore_permissions=True)

                new_employee.user_id = self.custom_new_company_email

            elif employee.user_id and not self.validate_user_in_details():
                # Move old user_id to new employee
                new_employee.user_id = employee.user_id
                employee.db_set("user_id", "")

            # Insert the new employee record
            frappe.flags.skip_bereavement_allocation = True
            new_employee.insert(ignore_permissions=True)

            # ✅ Copy Leave Allocation
            from hrms.hr.doctype.leave_application.leave_application import get_leave_details

            leave_data = get_leave_details(self.employee, self.transfer_date)

            for leave_type, details in leave_data.get("leave_allocation", {}).items():
                remaining_leaves = flt(details.get("remaining_leaves", 0))

                if remaining_leaves == 0 and leave_type in ["Bereavement Leave", "Paternity Leave", "Maternity Leave"]:
                    continue
                # if leave_type == "Bereavement Leave":
                # Skip if remaining is zero or invalid
                # if remaining_leaves <= 0:
                    # continue

                new_alloc = frappe.new_doc("Leave Allocation")
                new_alloc.employee = new_employee.name
                new_alloc.employee_name = new_employee.employee_name
                new_alloc.leave_type = leave_type
                new_alloc.from_date = self.transfer_date
                new_alloc.to_date = frappe.utils.getdate(f"31-12-{self.transfer_date.year}")  # Or fiscal year end
                new_alloc.new_leaves_allocated = remaining_leaves
                new_alloc.total_leaves_allocated = remaining_leaves

                # ✅ Add department and company from new_employee
                new_alloc.department = new_employee.department
                new_alloc.company = new_employee.company

                new_alloc.docstatus = 1
                new_alloc.flags.ignore_permissions = True
                new_alloc.insert(ignore_permissions=True)


            # Update transfer doc with new employee ID
            self.db_set("new_employee_id", new_employee.name)

            # ✅ Set old employee as Inactive
            employee.status = "Inactive"
            employee.relieving_date = self.transfer_date
            employee.flags.ignore_permissions = True
            employee.save()

            # ✅ Disable old user if custom_email_ is provided
            if employee.user_id and self.custom_email_:
                try:
                    old_user = frappe.get_doc("User", employee.user_id)
                    old_user.enabled = 0
                    old_user.email = self.custom_email_
                    old_user.flags.ignore_permissions = True
                    old_user.save()
                except Exception as e:
                    frappe.log_error(frappe.get_traceback(), "Failed to disable old user")

            # Set joining date in new employee
            new_employee.db_set("entity_date_of_joining", self.transfer_date)

        # else:
        #     # Non-duplicate transfers
        #     employee = update_employee_work_history(
        #         employee, self.transfer_details, date=self.transfer_date
        #     )

        #     if employee.branch:
        #         branch = frappe.db.get_value(
        #             "Branch", employee.branch,
        #             ["name","branch", "city", "state", "state_bifurcation", "zone"], as_dict=True
        #         )
        #         if branch:
        #             employee.branch_name = branch.branch
        #             employee.city = branch.city
        #             employee.state_bifurcation = branch.state_bifurcation
        #             employee.state = branch.state
        #             employee.zone = branch.zone

        #     if self.new_company and self.company != self.new_company:
        #         employee.company = self.new_company
        #         employee.entity_date_of_joining = self.transfer_date
        #     employee.save()

        else:
            # Non-duplicate transfers
            employee = update_employee_work_history(
                employee, self.transfer_details, date=self.transfer_date
            )

            # ✅ Update branch-related fields
            if employee.branch:
                branch = frappe.db.get_value(
                    "Branch", employee.branch,
                    ["name", "branch", "city", "state", "state_bifurcation", "zone"],
                    as_dict=True
                )
                if branch:
                    employee.branch_name = branch.branch
                    employee.city = branch.city
                    employee.state_bifurcation = branch.state_bifurcation
                    employee.state = branch.state
                    employee.zone = branch.zone
                    
                    from vastu.vastu.custom_scripts.employee.employee import get_hr_manager
                    # ✅ Fetch HR Manager details from State
                    if branch.state:
                        try:
                            user_id, user_code, user_name = get_hr_manager(employee.state)

                            employee.hr_manager = user_id
                            employee.custom_manager_code = user_code
                            employee.hr_manager_name = user_name
                            employee.save()
                        except Exception as e:
                            frappe.log_error(frappe.get_traceback(), "HR Manager Fetch Failed")
                            frappe.msgprint(f"Could not fetch HR Manager for state {branch.state}")

            # ✅ Update company info if changed
            if self.new_company and self.company != self.new_company:
                employee.company = self.new_company
                employee.entity_date_of_joining = self.transfer_date

            employee.save(ignore_permissions=True)

@frappe.whitelist()
def get_hr_manager(state):
    zone_doc = frappe.get_doc("State", state)
    if not zone_doc or not zone_doc.entity_manager:
        frappe.throw(f"Could not fetch HR Manager for state {state}")

    for i in zone_doc.entity_manager:
        emp = frappe.db.get_value(
            "Employee",
            {"employee_number": i.manager},  # safer if you have employee_number field
            ["name", "user_id"],
            as_dict=True,
        )

        if not emp:
            emp = frappe.db.get_value(
                "Employee",
                {"name": i.manager},  # fallback if name matches
                ["name", "user_id"],
                as_dict=True,
            )

        if not emp:
            frappe.throw(f"Employee not found for manager code {i.manager}")

        return emp.user_id, i.manager, i.manager_name


def autoname(doc,method):
    prefix = "TLV_"+doc.employee+".#"
    x = make_autoname(prefix)[0:-1]
    doc.name = x

def validate(doc,method):
    for i in  doc.transfer_details:
        if i.property =="L1 Manager":
            doc.custom_new_l1_manager = i.new
            doc.custom_change_l1_manager_ = 1

            if doc.custom_new_l1_manager:
                user = frappe.get_doc("User",doc.custom_new_l1_manager)
                
                doc.custom_new_l1_manager_name = user.full_name
                user.append('roles',{
                        "doctype": "Has Role",
                        "role":"L1 Manager"
                        })
                user.save(ignore_permissions=True)    


        if i.property =="L2 Manager":
            doc.custom_new_l2_manager = i.new
            doc.custom_change_l2_manager_ = 1   

            if doc.custom_new_l2_manager:
                user = frappe.get_doc("User",doc.custom_new_l2_manager)
                
                doc.custom_new_l2_manager_name = user.full_name
                user.append('roles',{
                        "doctype": "Has Role",
                        "role":"L2 Manager"
                        })
                user.save(ignore_permissions=True) 
            

def on_update(doc,method=None):
    ignore_permissions= True
    if doc.get('custom_new_l1_manager'):
        employee_user_permission_exists = frappe.db.exists(
                "User Permission", {"allow": "Employee", "for_value": doc.employee, "user": doc.get('custom_new_l1_manager')})
        if not employee_user_permission_exists:
            doc = frappe.get_doc(
                dict(
                    doctype="User Permission",
                    user=doc.get('custom_new_l1_manager'),
                    allow="Employee",
                    for_value=doc.employee,
                    is_default=0,
                    applicable_for=None,
                    apply_to_all_doctypes=1,
                    hide_descendants=0,
                )).insert(ignore_permissions=ignore_permissions)


    if doc.get('custom_new_l2_manager'):
        employee_user_permission_exists = frappe.db.exists(
                "User Permission", {"allow": "Employee", "for_value": doc.employee, "user": doc.get('custom_new_l2_manager')})
        if not employee_user_permission_exists:
            doc = frappe.get_doc(
                dict(
                    doctype="User Permission",
                    user=doc.get('custom_new_l2_manager'),
                    allow="Employee",
                    for_value=doc.employee,
                    is_default=0,
                    applicable_for=None,
                    apply_to_all_doctypes=1,
                    hide_descendants=0,
                )).insert(ignore_permissions=ignore_permissions)


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def filter_for_employee_transfer(doctype, txt, searchfield, start, page_len, filters):
    user = frappe.session.user
    if user == "Administrator":
        sql_query = frappe.db.sql("""
                        SELECT 
                            name, employee_name 
                        FROM tabEmployee te 
                        WHERE te.status = "Active" 
                            and te.confirmation_status in ('On Probation', 'Confirmed','Probation extended')
                    """)
    else:
        if "HR Manager" in frappe.get_roles(user):
            sql_query = frappe.db.sql(""" 
                        SELECT 
                            name, employee_name 
                        FROM tabEmployee te 
                        WHERE te.status = "Active" 
                            and te.confirmation_status in ('On Probation', 'Confirmed','Probation extended') 
                            and te.hr_manager = '{user}' and te.employee_name like %(txt)s or te.name like %(txt)s
                            LIMIT %(start)s, %(page_len)s
                """.format(**{
                    'key': searchfield,
                    'mcond': get_match_cond(doctype),
                    'user': user,
                }), {
                        'txt': "%{}%".format(txt),
                        '_txt': txt.replace("%", ""),
                        'start': start,
                        'page_len': page_len
                            })

        elif "L2 Manager" in frappe.get_roles(user):
            sql_query = frappe.db.sql("""
                        SELECT 
                            name, employee_name 
                        FROM tabEmployee te 
                        WHERE te.status = "Active" 
                            and te.confirmation_status in ('On Probation', 'Confirmed','Probation extended')
                            and te.l2_manager = '{user}' and te.employee_name like %(txt)s or te.name like %(txt)s
                            LIMIT %(start)s, %(page_len)s
                    """.format(**{
                    'key': searchfield,
                    'mcond': get_match_cond(doctype),
                    'user': user,
                }), {
                        'txt': "%{}%".format(txt),
                        '_txt': txt.replace("%", ""),
                        'start': start,
                        'page_len': page_len
                            })

        elif "L1 Manager" in frappe.get_roles(user):
            sql_query = frappe.db.sql("""
                        SELECT 
                            name, employee_name 
                            FROM tabEmployee te 
                            WHERE te.status = "Active" 
                                and te.confirmation_status in ('On Probation', 'Confirmed','Probation extended')
                                and te.l1_manager = '{user}' and te.employee_name like %(txt)s or te.name like %(txt)s
                                LIMIT %(start)s, %(page_len)s
                    """.format(**{
                    'key': searchfield,
                    'mcond': get_match_cond(doctype),
                    'user': user,
                }), {
                        'txt': "%{}%".format(txt),
                        '_txt': txt.replace("%", ""),
                        'start': start,
                        'page_len': page_len
                            })
        
       
        else:
            sql_query =frappe.db.sql(""" 
                SELECT name, employee_name FROM tabEmployee te WHERE te.status = "Active" and te.confirmation_status in ('On Probation', 'Confirmed','Probation extended')
            """)

    return sql_query


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def role_wise_users(doctype, txt, searchfield, start, page_len, filters, as_dict=False):

    if filters.get('role')=='l1_manager':
        data = 'L1 Manager'
    else:
        data = 'L2 Manager'                            
    users = frappe.db.sql("""
                SELECT DISTINCT usr.name ,usr.full_name 
                FROM tabUser usr
                INNER JOIN `tabHas Role` role
                ON usr.name = role.parent
                where role.role = '{data}' AND role.parenttype='{parenttype}' AND usr.enabled = "1" AND usr.full_name like %(txt)s
                LIMIT %(start)s, %(page_len)s
            """.format(**{
                'key': searchfield,
                'mcond': get_match_cond(doctype),
                'role': filters.get('role'),
                'data':data,
                'parenttype': "User",	
            }), {
                        'txt': "%{}%".format(txt),
                        '_txt': txt.replace("%", ""),
                        'start': start,
                        'page_len': page_len
                            })


    return users