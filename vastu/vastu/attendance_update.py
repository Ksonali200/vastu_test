import frappe
from datetime import datetime

from vastu.vastu.attendance_update import set_attendance_marked_for_exesiting_records
# from vastu.vastu.attendance_update import update_attendance_1 
# from vastu.vastu.attendance_update import emp_chekin_set_shift 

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
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_33" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_34" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_35" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_36" , queue='long',timeout=30000)
    frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_37" , queue='long',timeout=30000)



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


def update_attendance_33():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-10' AND '2025-02-11' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()


def update_attendance_34():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-11' AND '2025-02-12' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()


def update_attendance_35():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-12' AND '2025-02-13' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()



def update_attendance_36():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-13' AND '2025-02-14' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()           


def update_attendance_37():
    get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-02-14' AND '2025-02-15' """,as_dict=1)
    for i in get_emp_checkins:
        emp_checkin = frappe.get_doc("Employee Checkin",i.name)
        formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
        attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
        if attendance_exists:
            emp_checkin.db_set('attendance',attendance_exists)
            emp_checkin.db_set('skip_auto_attendance',1)
            frappe.db.commit()








































































# def update_attendance_1():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-01-01' AND '2024-08-01' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#             frappe.db.commit()


# def update_attendance_2():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-08-01' AND '2024-08-22' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#             frappe.db.commit()


# def update_attendance_3():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-08-22' AND '2024-09-01' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#             frappe.db.commit()


            
# def update_attendance_4():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-09-01' AND '2024-09-18' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#         frappe.db.commit()



# def update_attendance_5():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-09-18' AND '2024-10-01' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#             frappe.db.commit()

# def update_attendance_6():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-10-01' AND '2024-10-17' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#             frappe.db.commit()

# def update_attendance_7():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-10-17' AND '2024-11-01' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#             frappe.db.commit()

# def update_attendance_8():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-11-01' AND '2024-11-17' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#             frappe.db.commit()

# def update_attendance_9():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-11-17' AND '2024-12-01' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#             frappe.db.commit()

# def update_attendance_10():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-12-01' AND '2024-12-17' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#             frappe.db.commit()

# def update_attendance_11():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2024-12-17' AND '2025-01-01' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#             frappe.db.commit()

# def update_attendance_12():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-01' AND '2025-01-14' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#             frappe.db.commit()

# def update_attendance_13():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-14' AND '2025-01-17' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#             frappe.db.commit()

# def update_attendance_14():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-17' AND '2025-01-20' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#             frappe.db.commit()

# def update_attendance_15():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-20' AND '2025-01-22' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#             frappe.db.commit()

# def update_attendance_16():
#     get_emp_checkins = frappe.db.sql("""SELECT tec.name from `tabEmployee Checkin` tec where tec.attendance is NULL and tec.skip_auto_attendance = 0 and tec.time BETWEEN '2025-01-22' AND '2025-01-24' """,as_dict=1)
#     for i in get_emp_checkins:
#         emp_checkin = frappe.get_doc("Employee Checkin",i.name)
#         formatted_timestamp = emp_checkin.time.strftime("%Y-%m-%d")
#         attendance_exists = frappe.db.exists("Attendance", {'employee':emp_checkin.employee, 'attendance_date':formatted_timestamp})
#         if attendance_exists:
#             emp_checkin.db_set('attendance',attendance_exists)
#             emp_checkin.db_set('skip_auto_attendance',1)
#             frappe.db.commit()








    
    
    
    
    
    
    
    
    
    
    
    
    # frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_1" , queue='long',timeout=30000)
    # frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_2" , queue='long',timeout=30000)
    # frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_3" , queue='long',timeout=30000)
    # frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_4" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_5" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_6" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_7" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_8" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_9" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_10" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_11" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_12" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_13" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_14" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_15" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_16" , queue='long',timeout=30000)
    

    #.............

   
    
    # frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_25" , queue='long',timeout=30000)
    # frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_26" , queue='long',timeout=30000)
    # frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_27" , queue='long',timeout=30000)
    # frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_28" , queue='long',timeout=30000)
    # frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_29" , queue='long',timeout=30000)
    # frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_30" , queue='long',timeout=30000)
    # frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_31" , queue='long',timeout=30000)
    # frappe.enqueue(method="vastu.vastu.attendance_update.update_attendance_32" , queue='long',timeout=30000)





















# def emp_chekin_shift():
#     from hrms.hr.doctype.shift_assignment.shift_assignment import (get_actual_start_end_datetime_of_shift,)
#     from frappe.utils import cint, get_datetime
#     from frappe import _
    
#     emp_chekin_list = frappe.get_all("Employee Checkin", filters={'shift':['is','not set']})
#     for i in emp_chekin_list:
#         try:
#             emp_chekin_doc = frappe.get_doc("Employee Checkin", i.name)
            
#             if not (
#                 shift_actual_timings := get_actual_start_end_datetime_of_shift(
#                     emp_chekin_doc.employee, get_datetime(emp_chekin_doc.time), True
#                 )
#             ):
#                 emp_chekin_doc.shift = None
#                 return

#             if (
#                 shift_actual_timings.shift_type.determine_check_in_and_check_out
#                 == "Strictly based on Log Type in Employee Checkin"
#                 and not emp_chekin_doc.log_type
#                 and not emp_chekin_doc.skip_auto_attendance
#             ):
#                 frappe.throw(
#                     _("Log Type is required for check-ins falling in the shift: {0}.").format(
#                         shift_actual_timings.shift_type.name
#                     )
#                 )
#             if not emp_chekin_doc.attendance:
#                 emp_chekin_doc.db_set('shift',shift_actual_timings.shift_type.name)
#                 emp_chekin_doc.db_set('shift_actual_start',shift_actual_timings.actual_start)
#                 emp_chekin_doc.db_set('shift_actual_end',shift_actual_timings.actual_end)
#                 emp_chekin_doc.db_set('shift_start',shift_actual_timings.start_datetime)
#                 emp_chekin_doc.db_set('shift_end',shift_actual_timings.end_datetime)
#                 frappe.db.commit()
#         except Exception as e:
#             pass


# @frappe.whitelist()
# def emp_chekin_set_shift():
#     frappe.enqueue(method="vastu.vastu.attendance_update.emp_chekin_1" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.emp_chekin_2" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.emp_chekin_3" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.emp_chekin_4" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.emp_chekin_5" , queue='long',timeout=30000)
#     frappe.enqueue(method="vastu.vastu.attendance_update.emp_chekin_6" , queue='long',timeout=30000)


# def emp_chekin_1():
#     from hrms.hr.doctype.shift_assignment.shift_assignment import (get_actual_start_end_datetime_of_shift,)
#     from frappe.utils import cint, get_datetime
#     from frappe import _
    
#     emp_chekin_list = frappe.get_all("Employee Checkin", filters={"time":["between",['2024-01-01', '2024-09-01']],'shift_actual_start':['is','not set']})
#     for i in emp_chekin_list:
#         try:
#             emp_chekin_doc = frappe.get_doc("Employee Checkin", i.name)
            
#             if not (
#                 shift_actual_timings := get_actual_start_end_datetime_of_shift(
#                     emp_chekin_doc.employee, get_datetime(emp_chekin_doc.time), True
#                 )
#             ):
#                 emp_chekin_doc.shift = None
#                 return

#             if (
#                 shift_actual_timings.shift_type.determine_check_in_and_check_out
#                 == "Strictly based on Log Type in Employee Checkin"
#                 and not emp_chekin_doc.log_type
#                 and not emp_chekin_doc.skip_auto_attendance
#             ):
#                 frappe.throw(
#                     _("Log Type is required for check-ins falling in the shift: {0}.").format(
#                         shift_actual_timings.shift_type.name
#                     )
#                 )
#             if not emp_chekin_doc.attendance:
#                 emp_chekin_doc.db_set('shift',shift_actual_timings.shift_type.name)
#                 emp_chekin_doc.db_set('shift_actual_start',shift_actual_timings.actual_start)
#                 emp_chekin_doc.db_set('shift_actual_end',shift_actual_timings.actual_end)
#                 emp_chekin_doc.db_set('shift_start',shift_actual_timings.start_datetime)
#                 emp_chekin_doc.db_set('shift_end',shift_actual_timings.end_datetime)
#                 frappe.db.commit()
#         except Exception as e:
#             pass


# def emp_chekin_2():
#     from hrms.hr.doctype.shift_assignment.shift_assignment import (get_actual_start_end_datetime_of_shift,)
#     from frappe.utils import cint, get_datetime
#     from frappe import _
    
#     emp_chekin_list = frappe.get_all("Employee Checkin", filters={"time":["between",['2024-09-01', '2024-10-15']],'shift_actual_start':['is','not set']})
#     for i in emp_chekin_list:
#         try:
#             emp_chekin_doc = frappe.get_doc("Employee Checkin", i.name)
            
#             if not (
#                 shift_actual_timings := get_actual_start_end_datetime_of_shift(
#                     emp_chekin_doc.employee, get_datetime(emp_chekin_doc.time), True
#                 )
#             ):
#                 emp_chekin_doc.shift = None
#                 return

#             if (
#                 shift_actual_timings.shift_type.determine_check_in_and_check_out
#                 == "Strictly based on Log Type in Employee Checkin"
#                 and not emp_chekin_doc.log_type
#                 and not emp_chekin_doc.skip_auto_attendance
#             ):
#                 frappe.throw(
#                     _("Log Type is required for check-ins falling in the shift: {0}.").format(
#                         shift_actual_timings.shift_type.name
#                     )
#                 )
#             if not emp_chekin_doc.attendance:
#                 emp_chekin_doc.db_set('shift',shift_actual_timings.shift_type.name)
#                 emp_chekin_doc.db_set('shift_actual_start',shift_actual_timings.actual_start)
#                 emp_chekin_doc.db_set('shift_actual_end',shift_actual_timings.actual_end)
#                 emp_chekin_doc.db_set('shift_start',shift_actual_timings.start_datetime)
#                 emp_chekin_doc.db_set('shift_end',shift_actual_timings.end_datetime)
#                 frappe.db.commit()
#         except Exception as e:
#             pass


# def emp_chekin_3():
#     from hrms.hr.doctype.shift_assignment.shift_assignment import (get_actual_start_end_datetime_of_shift,)
#     from frappe.utils import cint, get_datetime
#     from frappe import _
    
#     emp_chekin_list = frappe.get_all("Employee Checkin", filters={"time":["between",['2024-10-15', '2024-11-15']],'shift_actual_start':['is','not set']})
#     for i in emp_chekin_list:
#         try:
#             emp_chekin_doc = frappe.get_doc("Employee Checkin", i.name)
            
#             if not (
#                 shift_actual_timings := get_actual_start_end_datetime_of_shift(
#                     emp_chekin_doc.employee, get_datetime(emp_chekin_doc.time), True
#                 )
#             ):
#                 emp_chekin_doc.shift = None
#                 return

#             if (
#                 shift_actual_timings.shift_type.determine_check_in_and_check_out
#                 == "Strictly based on Log Type in Employee Checkin"
#                 and not emp_chekin_doc.log_type
#                 and not emp_chekin_doc.skip_auto_attendance
#             ):
#                 frappe.throw(
#                     _("Log Type is required for check-ins falling in the shift: {0}.").format(
#                         shift_actual_timings.shift_type.name
#                     )
#                 )
#             if not emp_chekin_doc.attendance:
#                 emp_chekin_doc.db_set('shift',shift_actual_timings.shift_type.name)
#                 emp_chekin_doc.db_set('shift_actual_start',shift_actual_timings.actual_start)
#                 emp_chekin_doc.db_set('shift_actual_end',shift_actual_timings.actual_end)
#                 emp_chekin_doc.db_set('shift_start',shift_actual_timings.start_datetime)
#                 emp_chekin_doc.db_set('shift_end',shift_actual_timings.end_datetime)
#                 frappe.db.commit()
#         except Exception as e:
#             pass


# def emp_chekin_4():
#     from hrms.hr.doctype.shift_assignment.shift_assignment import (get_actual_start_end_datetime_of_shift,)
#     from frappe.utils import cint, get_datetime
#     from frappe import _
    
#     emp_chekin_list = frappe.get_all("Employee Checkin", filters={"time":["between",['2024-11-15', '2024-12-15']],'shift_actual_start':['is','not set']})
#     for i in emp_chekin_list:
#         try:
#             emp_chekin_doc = frappe.get_doc("Employee Checkin", i.name)
            
#             if not (
#                 shift_actual_timings := get_actual_start_end_datetime_of_shift(
#                     emp_chekin_doc.employee, get_datetime(emp_chekin_doc.time), True
#                 )
#             ):
#                 emp_chekin_doc.shift = None
#                 return

#             if (
#                 shift_actual_timings.shift_type.determine_check_in_and_check_out
#                 == "Strictly based on Log Type in Employee Checkin"
#                 and not emp_chekin_doc.log_type
#                 and not emp_chekin_doc.skip_auto_attendance
#             ):
#                 frappe.throw(
#                     _("Log Type is required for check-ins falling in the shift: {0}.").format(
#                         shift_actual_timings.shift_type.name
#                     )
#                 )
#             if not emp_chekin_doc.attendance:
#                 emp_chekin_doc.db_set('shift',shift_actual_timings.shift_type.name)
#                 emp_chekin_doc.db_set('shift_actual_start',shift_actual_timings.actual_start)
#                 emp_chekin_doc.db_set('shift_actual_end',shift_actual_timings.actual_end)
#                 emp_chekin_doc.db_set('shift_start',shift_actual_timings.start_datetime)
#                 emp_chekin_doc.db_set('shift_end',shift_actual_timings.end_datetime)
#                 frappe.db.commit()
#         except Exception as e:
#             pass


# def emp_chekin_5():
#     from hrms.hr.doctype.shift_assignment.shift_assignment import (get_actual_start_end_datetime_of_shift,)
#     from frappe.utils import cint, get_datetime
#     from frappe import _
    
#     emp_chekin_list = frappe.get_all("Employee Checkin", filters={"time":["between",['2024-12-15', '2025-01-15']],'shift_actual_start':['is','not set']})
#     for i in emp_chekin_list:
#         try:
#             emp_chekin_doc = frappe.get_doc("Employee Checkin", i.name)
            
#             if not (
#                 shift_actual_timings := get_actual_start_end_datetime_of_shift(
#                     emp_chekin_doc.employee, get_datetime(emp_chekin_doc.time), True
#                 )
#             ):
#                 emp_chekin_doc.shift = None
#                 return

#             if (
#                 shift_actual_timings.shift_type.determine_check_in_and_check_out
#                 == "Strictly based on Log Type in Employee Checkin"
#                 and not emp_chekin_doc.log_type
#                 and not emp_chekin_doc.skip_auto_attendance
#             ):
#                 frappe.throw(
#                     _("Log Type is required for check-ins falling in the shift: {0}.").format(
#                         shift_actual_timings.shift_type.name
#                     )
#                 )
#             if not emp_chekin_doc.attendance:
#                 emp_chekin_doc.db_set('shift',shift_actual_timings.shift_type.name)
#                 emp_chekin_doc.db_set('shift_actual_start',shift_actual_timings.actual_start)
#                 emp_chekin_doc.db_set('shift_actual_end',shift_actual_timings.actual_end)
#                 emp_chekin_doc.db_set('shift_start',shift_actual_timings.start_datetime)
#                 emp_chekin_doc.db_set('shift_end',shift_actual_timings.end_datetime)
#                 frappe.db.commit()
#         except Exception as e:
#             pass


# def emp_chekin_6():
#     from hrms.hr.doctype.shift_assignment.shift_assignment import (get_actual_start_end_datetime_of_shift,)
#     from frappe.utils import cint, get_datetime
#     from frappe import _
    
#     emp_chekin_list = frappe.get_all("Employee Checkin", filters={"time":["between",['2025-01-15', '2025-02-15']],'shift_actual_start':['is','not set']})
#     for i in emp_chekin_list:
#         try:
#             emp_chekin_doc = frappe.get_doc("Employee Checkin", i.name)
            
#             if not (
#                 shift_actual_timings := get_actual_start_end_datetime_of_shift(
#                     emp_chekin_doc.employee, get_datetime(emp_chekin_doc.time), True
#                 )
#             ):
#                 emp_chekin_doc.shift = None
#                 return

#             if (
#                 shift_actual_timings.shift_type.determine_check_in_and_check_out
#                 == "Strictly based on Log Type in Employee Checkin"
#                 and not emp_chekin_doc.log_type
#                 and not emp_chekin_doc.skip_auto_attendance
#             ):
#                 frappe.throw(
#                     _("Log Type is required for check-ins falling in the shift: {0}.").format(
#                         shift_actual_timings.shift_type.name
#                     )
#                 )
#             if not emp_chekin_doc.attendance:
#                 emp_chekin_doc.db_set('shift',shift_actual_timings.shift_type.name)
#                 emp_chekin_doc.db_set('shift_actual_start',shift_actual_timings.actual_start)
#                 emp_chekin_doc.db_set('shift_actual_end',shift_actual_timings.actual_end)
#                 emp_chekin_doc.db_set('shift_start',shift_actual_timings.start_datetime)
#                 emp_chekin_doc.db_set('shift_end',shift_actual_timings.end_datetime)
#                 frappe.db.commit()
#         except Exception as e:
#             pass




