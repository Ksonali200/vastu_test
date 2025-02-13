import frappe
from datetime import datetime

# from vastu.vastu.attendance_update import set_attendance_marked_for_exesiting_records 

@frappe.whitelist()
def set_attendance_marked_for_exesiting_records():
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_17" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_18" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_19" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_20" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_21" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_22" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_23" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_24" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_25" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_26" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_27" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_28" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_29" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_30" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_31" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_32" , queue='long',timeout=30000)


def update_attendance_17():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-24' AND '2025-01-25' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_18():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-25' AND '2025-01-26' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_19():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-26' AND '2025-01-27' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_20():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-27' AND '2025-01-28' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_21():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-28' AND '2025-01-29' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_22():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-29' AND '2025-01-30' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_23():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-30' AND '2025-01-31' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_24():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-31' AND '2025-02-01' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_25():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-01' AND '2025-02-02' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_26():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-03' AND '2025-02-04' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_27():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-04' AND '2025-02-05' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_28():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-05' AND '2025-02-06' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_29():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-06' AND '2025-02-07' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_30():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-07' AND '2025-02-08' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_31():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-08' AND '2025-02-09' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_32():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-09' AND '2025-02-10' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

