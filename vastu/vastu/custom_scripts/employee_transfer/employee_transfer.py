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
               
            new_employee.insert(ignore_permissions=True)
            self.db_set("new_employee_id", new_employee.name)
            # relieve the old employee
            employee.db_set("relieving_date", self.transfer_date)
            employee.db_set("status", "Left")
            new_employee.db_set("entity_date_of_joining" , today())


        else:
            employee = update_employee_work_history(
                employee, self.transfer_details, date=self.transfer_date
            )
            if self.new_company and self.company != self.new_company:
                employee.company = self.new_company
                # employee.date_of_joining = self.transfer_date
                employee.entity_date_of_joining = self.transfer_date
            employee.save()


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