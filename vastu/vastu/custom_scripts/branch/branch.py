
import frappe


def validate(doc,method):
    fetch_entity_manager(doc.zone)

    # emp_list = frappe.get_all("Employee", filters={"status":"Active", "branch": doc.branch_code})

    # for hr in emp_list:
    #     emp_doc = frappe.get_doc("Employee", hr.name)
    #     if emp_doc.hr_manager:
    #         hr_permission_list = frappe.get_all("User Permission" , filters={"user":emp_doc.hr_manager , "allow":"Employee","for_value": emp_doc.name})
    #         for users in hr_permission_list:
    #             frappe.delete_doc("User Permission", users.name, ignore_permissions =True)

        

    # for i in emp_list:
    #     emp_doc = frappe.get_doc("Employee", i.name)
    #     emp_doc.db_set("branch_name", doc.branch)
    #     emp_doc.db_set("city", doc.city)
    #     emp_doc.db_set("state_bifurcation", doc.state_bifurcation)
    #     emp_doc.db_set("state", doc.state)
    #     emp_doc.db_set("zone", doc.zone)
    #     if emp_doc.state:
    #         get_holiday = frappe.get_all('Holiday List', filters={'custom_state':emp_doc.state})
    #         if get_holiday:
    #             frappe.db.set_value("Employee", emp_doc.name, "holiday_list", get_holiday[0].name)
        
    #     for j in doc.custom_entity_manager:
    #         emp_doc.db_set("hr_manager", j.company_email)
    #         emp_doc.db_set("hr_manager_name", j.manager_name)
    #         emp_doc.db_set("custom_hr_manager_code", j.manager)
    #         frappe.db.commit()


    # for hr_p in emp_list:
    #     emp_doc = frappe.get_doc("Employee", hr_p.name)
    #     ignore_permissions= True
    #     if emp_doc.hr_manager:
    #         employee_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Employee", "for_value": emp_doc.name, "user":emp_doc.hr_manager})
    #         if not employee_user_permission_exists:
    #             doc = frappe.get_doc(
    #                 dict(
    #                     doctype="User Permission",
    #                     user=emp_doc.hr_manager,
    #                     allow="Employee",
    #                     for_value=emp_doc.name,
    #                     is_default=0,
    #                     applicable_for=None,
    #                     apply_to_all_doctypes=1,
    #                     hide_descendants=0,
    #                 )).insert(ignore_permissions=ignore_permissions)

    # for k in emp_list:
    #     ignore_permissions= True
    #     emp_doc = frappe.get_doc("Employee", k.name)
    #     if emp_doc.user_id:
    #         user_permission_list = frappe.get_all("User Permission" , filters={"user":emp_doc.user_id , "allow":"Holiday List"})
    #         for users in user_permission_list:
    #             frappe.delete_doc("User Permission", users.name, ignore_permissions =True)


    # for j in emp_list:
    #     emp_doc = frappe.get_doc("Employee", j.name)
    #     ignore_permissions= True
    #     if emp_doc.user_id:
    #         holiday_user_permission_exists = frappe.db.exists("User Permission", {"allow": "Holiday List", "for_value": emp_doc.holiday_list, "user": emp_doc.user_id})
    #         if not holiday_user_permission_exists:
    #             doc = frappe.get_doc(
    #                 dict(
    #                     doctype="User Permission",
    #                     user = emp_doc.user_id,
    #                     allow="Holiday List",
    #                     for_value= emp_doc.holiday_list,
    #                     is_default=0,
    #                     applicable_for=None,
    #                     apply_to_all_doctypes=1,
    #                     hide_descendants=0,
    #                 )).insert(ignore_permissions=ignore_permissions)
    # frappe.msgprint("Branch update Successfully")

        
            


@frappe.whitelist()
def fetch_entity_manager(zone):
    zone_doc = frappe.get_doc('Zone', zone)
    return zone_doc

