import frappe
from datetime import datetime



@frappe.whitelist()
def set_attendance_marked_for_exesiting_records():
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_1" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_2" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_3" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_4" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_5" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_6" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_7" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_8" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_9" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_10" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_11" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_12" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_13" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_14" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_15" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_16" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_17" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_18" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_19" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_20" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_21" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_22" , queue='long',timeout=30000)

def update_attendance_1():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-01-01' AND '2024-08-01' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_2():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-08-01' AND '2024-08-22' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_3():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-08-22' AND '2024-09-01' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_4():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-09-01' AND '2024-09-18' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_5():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-09-18' AND '2024-10-01' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_6():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-10-01' AND '2024-10-17' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_7():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-10-17' AND '2024-11-01' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_8():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-11-01' AND '2024-11-17' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_9():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-11-17' AND '2024-12-01' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_10():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-12-01' AND '2024-12-17' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_11():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-12-17' AND '2025-01-01' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_12():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-01' AND '2025-01-14' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_13():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-14' AND '2025-01-17' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_14():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-17' AND '2025-01-20' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_15():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-20' AND '2025-01-22' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_16():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-22' AND '2025-01-24' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_17():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-24' AND '2025-01-27' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_18():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-27' AND '2025-01-29' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_19():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-29' AND '2025-02-01' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_20():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-01' AND '2025-02-04' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_21():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-04' AND '2025-02-06' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

def update_attendance_22():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-06' AND '2025-02-13' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()

