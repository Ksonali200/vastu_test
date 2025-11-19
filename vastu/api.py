
from dataclasses import fields
import frappe
from frappe import _
from frappe import session
from frappe import conf
import base64
from frappe.model.document import Document
from frappe.utils import (
    add_days,
    cint,
    cstr,
    format_date,
    get_datetime,
    get_link_to_form,
    getdate,
    nowdate,
)
from frappe.model.mapper import get_mapped_doc
from datetime import date, timedelta, datetime
import json
import requests
import pytz
from pytz import timezone
from frappe.utils.file_manager import save_file, save_file_on_filesystem
from functools import reduce
from frappe.core.doctype.user.user import *
# from dateutil import relativedelta
import datetime
from dateutil.relativedelta import relativedelta
from lms.lms.md import find_macros
# from lms.lms.utils import get_course_progress
from vastu.vastu.custom_scripts.lms_course_progress.lms_course_progress import get_course_progress
from erpnext.setup.doctype.employee.employee import get_holiday_list_for_employee

# Fetch Job Applicant Data From Vastu Carrer Portal to ERP
@frappe.whitelist(allow_guest= True)
def create_vastu_career_page():
    res = {}
    try:
        x = json.loads(frappe.request.data)
        vastu_doc = frappe.new_doc("Vastu Career Page")

        vastu_doc.applicant_name = x["applicant_name"]
        vastu_doc.email_id = x["email"]
        vastu_doc.current_ctc = x["current_ctc"]
        vastu_doc.mobile_number = x["mobile_number"]
        vastu_doc.preferred_location = x["preferred_location"]
        vastu_doc.expected_ctc = x["expected_ctc"]
        vastu_doc.save()
        fil = save_file(fname="resume_1.pdf", content=x["upload_cvresume"], dt="Vastu Career Page",
                            dn=vastu_doc.name, folder=None, decode=True, is_private=0, df='attechment')
        # vastu_doc.upload_cvresume = fil
        # vastu_doc.db_set("upload_cvresume",fil)
        res = {'status': 1, 'message': 'Record created successfully'} 
    except Exception as e:
        frappe.log_error("Error while create stock inward", e)
        res = {'status': 0, 'message': e}
        frappe.throw(e)
    return res

# Fetch Vastu Carrer Portal data from selected fields on particular Filter in Job Opning doctype ERP
@frappe.whitelist(allow_guest=True)
def get_job_opening_list(department=None, designation=None,location=None):
    filter = {"status" : "Open"}
    if department:
        filter["department"] = department

    if designation:
        filter["designation"] = designation

    if location:
        filter["location"] = location
    
    data = frappe.get_all('Job Opening', filters=filter, fields=["job_title", "department", "custom_date", "location", "designation", "description","job_code","job_type"],
                          start=0, page_length=50000, order_by="name desc")
    
    return data


# Fetch Vastu Carrer Portal data from all fields on particular Filter Job Opning doctype ERP
@frappe.whitelist(allow_guest=True)
def get_job_opening_list_by_job_code(job_code=None):
    filter = {"status" : "Open"}
    
    if job_code:
        filter["job_code"] = job_code
    
    data = frappe.get_all('Job Opening', filters=filter, fields=["*"],
                          start=0, page_length=50000, order_by="name desc")
    
    return data

@frappe.whitelist()
def create_employee_terminations(source_name, target_doc=None):	
    def set_missing_values(source, target):
        employee_doc = frappe.get_doc("Employee",source.employee)
        if employee_doc:
            target.offer_date = employee_doc.get('scheduled_confirmation_date')
            target.branch = employee_doc.get('branch')
            target.designation = employee_doc.get('designation')
            target.parent_designation = employee_doc.get('parent_designation')
            target.personal_email = employee_doc.get('personal_email')
            target.company_email = employee_doc.get('company_email')
         
         

         
    doclist = get_mapped_doc("Employee Absconding",
        source_name,{
            "Employee Absconding": {
                "doctype": "Employee Termination",
                "field_map": {
                    "employee": "employee",
                },
            }
        },
        target_doc,
        set_missing_values,
        ignore_permissions=True)
    return doclist


def check_absent_employee(X_date=None):
    if X_date:
        current_date = X_date
    else:
        current_date = date.today().isoformat()


    if type(current_date) == str:
        current_date = datetime.strptime(current_date, '%Y-%m-%d').date()

    start_before = (current_date - timedelta(days=1)).isoformat()
    end_before = (current_date - timedelta(days=3)).isoformat()
    
    end_before_1 = datetime.strptime(end_before, '%Y-%m-%d').date()

    emp_list= frappe.get_all("Employee" , filters={'status':'Active'})
    for i in emp_list:
        emp_doc= frappe.get_doc("Employee", i.name)

        attendance_list = frappe.get_all("Attendance", filters={'employee': emp_doc.name ,'attendance_date' :['between', [end_before, start_before]]})
        if len(attendance_list) >= 3:
        
            # role_user = ["manjeetkhatri008@gmail.com"]
            role_user = [emp_doc.l1_manager ,emp_doc.l2_manager ]
            
            # user_list = frappe.get_all('User')

            # for i in user_list:
            #     if i.name != 'Administrator':
            #         if "HR User" in frappe.get_roles(i.name) or "HR Manager" in frappe.get_roles(i.name):
            #             role_user.append(i.name)

            msg = """"""
            msg += """
                    <p> I hope this message finds you well. It has been observed that <b> {0} </b> were absent from last Three Days without any leave approval.</p>

                    <p>Regards,<br>
                    {1} Team</p> """.format(emp_doc.employee_name, emp_doc.company )
            
            
            frappe.sendmail(recipients=role_user,
                        sender = 'hr.notifications@vastuhfc.com',
                        message=msg,
                        subject = "Notification: Employee Absent",
                        now=True,
                        )


#login API
@frappe.whitelist(allow_guest=True)
def login(data=None):
    data = json.loads(frappe.request.data)
    return {"status_code":200, "success":True, "error":"", "data":'This API is not in use'}
    
#     site_url = frappe.utils.get_url()

#     url = f"{site_url}/api/method/login"

#     print('uuuuuuuuuuu', url)
    
#     response=requests.post(url, data={"usr":data.get("username"), "pwd":data.get("password")})
    # if response.status_code == 200:
    #     response_text = json.loads(response.text)
    #     token=generate_token(data)      
    #     response_text["Authorization"] = token.get("Authorization")
    #     response_text["email_id"] = frappe.db.get_value("User", data.get("username"), "email")
    #     # response_text["sid"] = frappe.session.sid
    #     if "System Manager" in frappe.get_roles(data.get("username")) :
    #         response_text["role_profile_name"] = "Administrator"
    #     else:
    #         response_text["role_profile_name"] = frappe.db.get_value('User', data.get("username"), "role_profile_name")
    #     response_text["user_id"] = frappe.db.get_value("User Details",{"user_email":data.get("username")},"name")
        
    #     return {"status_code":200, "success":True, "error":"", "data":response_text}
    # else:
    #     return {"status_code":401, "success":False, "error":"Invalid Username or Password"}


def generate_token(data=None):
    user_details = frappe.get_doc("User", data.get("username"))
    api_secret = frappe.generate_hash(length=15)
    # if api key is not set generate api key
    if not user_details.api_key:
        api_key = frappe.generate_hash(length=15)
        user_details.api_key = api_key
    user_details.api_secret = api_secret
    user_details.save(ignore_permissions=True)

    generated_secret = frappe.utils.password.get_decrypted_password("User", data.get("username"), fieldname='api_secret')
    api_key = frappe.db.get_value("User", data.get("username"), "api_key")
    return {"status":200, "Authorization": "token {}:{}".format(api_key, generated_secret), "response":"Successfully"}


@frappe.whitelist(allow_guest = True)
def employees_checkin(data=None):
    try:
        if frappe.request.method == "POST":
            get_timezone = frappe.db.get_single_value('System Settings', 'time_zone') or 'Asia/Kolkata'
            #todays_datetime = datetime.now(timezone(get_timezone)).strftime('%Y-%m-%d %H:%M:%S')
            todays_date = date.today()
            data = json.loads(frappe.request.data)
            datetime_object = datetime.datetime.strptime(data['Punch Time'], '%Y-%m-%d %H:%M:%S')
            emp_holiday_list = frappe.db.get_value('Employee', {'name':data['emp_id']}, 'holiday_list')

            shift = frappe.db.get_value('Employee', {'name':data['emp_id']},'default_shift')
            if emp_holiday_list:
                get_holidays = frappe.db.sql("""SELECT holiday_date from `tabHoliday` where parent = '{0}' """.format(emp_holiday_list), as_dict=1)
                get_holiday_list = [(item.holiday_date) for item in get_holidays]
                if datetime_object.date() in get_holiday_list:
                    return {'Error':'You can not checkin/checkout on holiday!'}
                else:
                    if data['Punch Type'] == 'IN':
                        employee_checkin = frappe.new_doc("Employee Checkin")
                        employee_checkin.employee = data['emp_id']
                        employee_checkin.time = data['Punch Time']
                        employee_checkin.log_type = data['Punch Type']
                        employee_checkin.shift = str(shift)
                        employee_checkin.save(ignore_permissions=True)
                        frappe.db.commit()
                        if employee_checkin.name != 'None':
                            get_doc = frappe.get_doc('Employee Checkin', employee_checkin.name)
                            get_doc.fetch_shift()
                            get_doc.reload()
                            return {"status_code":200, "success":True,"data":{"Refeence ID":employee_checkin.name}}
                        else:
                            pass
                    elif data['Punch Type'] == 'OUT':
                        employee_checkout = frappe.new_doc("Employee Checkin")
                        employee_checkout.employee = data['emp_id']
                        employee_checkout.time = data['Punch Time']
                        employee_checkout.log_type = 'OUT'
                        employee_checkout.shift = str(shift)
                        employee_checkout.save(ignore_permissions=True)
                        frappe.db.commit()
                        if employee_checkout.name != 'None':
                            get_doc = frappe.get_doc('Employee Checkin', employee_checkout.name)
                            get_doc.fetch_shift()
                            get_doc.reload()
                            return {"status_code":200, "success":True, "error":"", "data":{"Refeence ID":employee_checkout.name}}
                        else:
                            pass
        else:
            return {'status_code':400, "Error":"Method is POST"}
    except Exception as e:
        return {"status_code":200, "success":True,"data":{e}}

#/home/user/vastu_finance/frappe-bench/apps/vastu/vastu/api.py


@frappe.whitelist(methods = ["POST"], allow_guest=True)
def get_test_response_api(data=None):
    data = json.loads(frappe.request.data)
    #get max marks obtained
    maxMarks = sum(int(response['correctAnswerValue']) for response in data['studentResponse']['responses'])
    #get total marks
    totalMarks = int(data['studentResponse']['totalMarks'])
    #get actual marks
    ActualMarks = int(int(totalMarks)/int(maxMarks)) * 100
    #get user
    get_user = str(data['studentResponse']['userData']['email'])

    get_doc = frappe.get_doc("Job Applicant",get_user)

    if get_doc:
        try:
            if int(ActualMarks) >= 35:
                get_doc.custom_max_marks = ActualMarks
                get_doc.custom_test_result = 'Pass'
                get_doc.save(ignore_permissions=True)
                frappe.db.set_value('Job Applicant', {'name':get_doc.name}, 'custom_max_marks', ActualMarks)
                frappe.db.commit()
            elif int(ActualMarks) < 35:
                get_doc.custom_max_marks = ActualMarks
                get_doc.custom_test_result = 'Fail'
                get_doc.save(ignore_permissions=True)
                frappe.db.set_value('Job Applicant', {'name':get_doc.name}, 'custom_max_marks', ActualMarks)
                frappe.db.commit()

        except Exception as e:
            frappe.log_error("Error while getting actual marks", e)
    else:
        pass



@frappe.whitelist(methods = ["POST"])
def employee_creation(data=None):
    pass


@frappe.whitelist(allow_guest=True)
def employee_updation(data=None):
    try:
        if frappe.request.method == "POST":
            data = json.loads(frappe.request.data)
            frappe.log_error("..........data.......",data)
            site_url = frappe.utils.get_url()
            url = f"{site_url}/api/method/login"
            frappe.log_error("api 1",url)

            frappe.log_error(".........1.1........",data.get("username"))
            frappe.log_error(".........1.2........",data.get("password"))
            response=requests.post(url, data={"usr":data.get("username"), "pwd":data.get("password")})
            frappe.log_error("api 2",response)

            if response.status_code == 200:
                frappe.log_error("api 3",response.status_code)

                get_emp = frappe.db.sql("""SELECT data, docname from `tabVersion` where ref_doctype = 'Employee' and creation >= (now() - interval 4 HOUR)""", as_dict=1)
                get_new_emp = frappe.db.sql("""SELECT * from `tabEmployee` where creation > (now() - interval 4 HOUR) """, as_dict =1)

                if get_new_emp:
                    for row in get_new_emp:
                        row.update({'Action':'Create'})

                if len(get_emp) != 0:
                    for row in get_emp:
                        data = json.loads(row['data'])
                        if 'changed' in data:
                            for i in data['changed']:
                                if i[0] == 'sent_confirmation' and i[1] == 0 and i[2] == 1:
                                    data1 = json.loads(row['data'])
                                    get_data = frappe.db.get_list('Employee', filters={'name':row.get('docname')}, fields=['*'])
                                    data1.update({'changed':get_data})
                                    row['data'] = data1
                                    row.update({'Action':'Create'})
                                else:
                                    row.update({'Action':'Update'})
                        if 'added' in data:
                            for i in data['added']:
                                if i[0] == 'sent_confirmation' and i[1] == 0 and i[2] == 1:
                                    data1 = json.loads(row['data'])
                                    get_data = frappe.db.get_list('Employee', filters={'name':row.get('docname')}, fields=['*'])
                                    data1.update({'added':get_data})
                                    row['data'] = data1
                                    row.update({'Action':'Create'})
                                else:
                                    row.update({'Action':'Update'})

                        if 'removed' in data:
                            for i in data['removed']:
                                if i[0] == 'sent_confirmation' and i[1] == 0 and i[2] == 1:
                                    data1 = json.loads(row['data'])
                                    get_data = frappe.db.get_list('Employee', filters={'name':row.get('docname')}, fields=['*'])
                                    data1.update({'removed':get_data})
                                    row['data'] = data1
                                    row.update({'Action':'Create'})
                                else:
                                    row.update({'Action':'Update'})

                    get_emp.append({"Create" :get_new_emp})
                    # get_emp.append(get_new_emp)
                    frappe.log_error("api 4",get_emp)
                    return {"status_code":200, "success":True, 'Emp_data':get_emp}

                elif len(get_new_emp) != 0 and len(get_emp) == 0:
                    frappe.log_error("api 5",get_emp)
                    return {"status_code":200, "success":True, 'Emp_data':get_new_emp}

                else:
                    frappe.log_error("api 5",get_emp)
                    return {'status_code':200, "success":True, 'Emp_data':'There is no data available'}
            else:
                frappe.log_error("api 6",'get_emp')
                return {'status_code':500, 'message':'Invalid login credentials'}
        else:
            frappe.log_error("api 7",'get_emp')
            return {'status_code':400, "success":False, 'message':'This is POST API'}
    except Exception as e:
        frappe.log_error("Error while getting employee updates", frappe.get_traceback(e))




@frappe.whitelist(allow_guest=True)
def get_esign_success_data(docid, status=None, digio_doc_id=None, message=None):
    digio_setting = frappe.get_single("Digio Setting")
    if digio_setting.select_mode == "Sendbox":
        URL = "https://ext.digio.in:444/v2/client/document/download?document_id=%s" %(docid)
        TOKEN = digio_setting.snadbox_token
    if digio_setting.select_mode == "Production":
        URL =  "https://api.digio.in/v2/client/document/download?document_id=%s" %(docid)
        TOKEN = digio_setting.production_token


    payload = {}
    headers = {
        'authorization': str(TOKEN)
    }
    response = requests.request("GET", URL, headers=headers, data=payload)

 
    esign_doc = frappe.get_all("E sign Request", filters={"digio_doc_id": docid})

    if esign_doc:
        eDoc = frappe.get_doc("E sign Request", esign_doc[0].name)
       
       
        eDoc.e_sign_completed = 1

        # file_name =  digio_setting.file_path + docid + '.pdf'
        # with open(file_name, "wb") as file:
        #     file.write(response.content)
        # with open(file_name, "rb") as pdf_file:
        encoded_string = base64.b64encode(response.content)
        # encoded_string = base64.b64encode(pdf_file.read())
        fil = save_file(fname=docid+".pdf", content=encoded_string, dt="E sign Request", dn=eDoc.name,
                            folder=None, decode=True, is_private=0, df='attechment')
        # eDoc.save(ignore_permissions=True)
        eDoc.db_set("e_sign_completed",1)
        appointment_latter_doc = frappe.get_doc("Appointment Letter", eDoc.reference_doc)
        y=[]
        temp={}
        temp["fid"]=fil.name
        y.append(temp)
        frappe.sendmail(recipients=appointment_latter_doc.custom_email_address,
								sender = "hr.notifications@vastuhfc.com", 
								subject="Esign Succssfully Completed !",
								message="Get your esigned file here ",
								attachments=y,
								now=True)
        
        eDoc.db_set("mail_sent",1)
        frappe.db.commit()


@frappe.whitelist(methods=['POST'], allow_guest=True)
def custom_generate_keys(data = None):
    get_users = frappe.db.sql("""SELECT name from `tabUser` where api_key is NULL and api_secret is NULL limit 100""", as_dict=1)
    
    get_user_list = [item.name for item in get_users]

    try:
        if get_users:
            for i in get_user_list:
                get_api_secret = generate_keys(i)
        else:
            pass
    except Exception as e:
        frappe.log_error("Error while create stock inward", e)

@frappe.whitelist()
def validate_lesson(course,lesson):
    quiz_ids = frappe.get_value("Course Lesson", lesson , "quiz_id")
    lessons = frappe.get_list("Course Lesson" ,filters={'course':course})
    progress_lesson = frappe.get_all("LMS Course Progress",filters={'course':course , 'member':frappe.session.user})
    if quiz_ids:
        if len(progress_lesson)>=len(lessons)-1:
            return 0
        else:
            return 1


@frappe.whitelist()
def save_progress(lesson, course, status):
    membership = frappe.db.exists(
        "LMS Enrollment", {"member": frappe.session.user, "course": course}
    )
    if not membership:
        return 0

    body = frappe.db.get_value("Course Lesson", lesson, "body")
    macros = find_macros(body)
    quizzes = [value for name, value in macros if name == "Quiz"]

    for quiz in quizzes:
        passing_percentage = frappe.db.get_value("LMS Quiz", quiz, "passing_percentage")
        if not frappe.db.exists(

            "LMS Quiz Submission",
            {
                "quiz": quiz,
                "owner": frappe.session.user,
                "percentage": [">=", passing_percentage],
            },
        ):
            return 0

    filters = {"lesson": lesson, "owner": frappe.session.user, "course": course}
    if frappe.db.exists("LMS Course Progress", filters):
        doc = frappe.get_doc("LMS Course Progress", filters)
        doc.status = status
        doc.save(ignore_permissions=True)
    else:
        frappe.get_doc(
            {
                "doctype": "LMS Course Progress",
                "lesson": lesson,
                "status": status,
                "member": frappe.session.user,
            }
        ).save(ignore_permissions=True)


    progress = get_course_progress(course)

    frappe.db.set_value("LMS Enrollment", membership, "progress", progress)

    return progress








@frappe.whitelist()
def save_current_lesson(course_name, lesson_name):
    """Saves the current lesson for a student/mentor."""
    name = frappe.get_value(
        doctype="LMS Enrollment",
        filters={"course": course_name, "member": frappe.session.user},
        fieldname="name",
    )
    if not name:
        return
    doc = frappe.get_doc("LMS Enrollment", name)
    doc.current_lesson = lesson_name
    doc.save(ignore_permissions=True)
    return {"current_lesson": doc.current_lesson}
            

@frappe.whitelist()
def get_details_report(employee=None):
    html = """
                <style>
                    h1,h2,h3,h4,h5,p{
                        margin: 0 !important;
                    }
                   
                    table tr td,
                    table tr th{
                        padding: 3px; 
                        border: 1px solid black; 
                        border-collapse: collapse;
                    }
                    .purchase_padding{
                        padding: 3px 3px 5px 8px; 
                    }
                    .bg_cell{
                        background-color: #D5D8DC;
                    }
                    .terms_padding{
                        padding: 3px 3px 3px 27px;
                    }
                    .padding5{
                        padding: 5px;
                    }
                    .border0{
                        border:none;
                    }
                    </style> """

    query = """
                SELECT te.state,
                    COUNT(ter.name) as no_of_rec 
                FROM `tabEmployee Resignation` ter 
                LEFT JOIN tabEmployee te on te.name =ter.employee 
                GROUP BY te.state 
            """
    data = frappe.db.sql(query, as_dict=1)

    html_inner_row = """"""
    for i in data:
        print("-------------------",i)
        html_inner_row +="""
                            <tr>
                                <th>%s</th>
                                <th>%s</th>
                            </tr>"""%(i["state"],
                                      i["no_of_rec"])

        print("[[[[[[[[[[[]]]]]]]]]]]",html_inner_row)

    html_inner ="""
                    
                    <table width="30%" bgcolor="#fff" align="left" cellpadding="0" cellspacing="0" style="@import url('https://fonts.googleapis.com/css2?family=Roboto:ital,wght@0,500;1,400&display=swap');">
                       <tbody>
                            <table width="30%" style="border-collapse: collapse; font-family: 'Roboto', sans-serif;">

                                <tr style="background-color: lightblue">
                                     
                                      <th colspan="1" style="width:15%; border-bottom: 0; border-collapse: collapse; text-align: center; vertical-align: top; border-top: 1px solid black; border-left: 1px solid black; border-bottom: 1px solid black;">
                                          State
                                      </th>
                                      <th colspan="1" style="width:10%; border-bottom: 0; border-collapse: collapse; text-align: center; vertical-align: top; border-top: 1px solid black; border-left: none; border-bottom: 1px solid black;">
                                          Count Of Resignations
                                      </th>
                                      
                                </tr>{0}
                            </table>
                        </tbody>    
                    </table>""".format(html_inner_row)

    html += html_inner   

    query1 = """
                SELECT te.name as emp_code,
                    te.employee_name,
                    te.status,
                    te.company,
                    te.designation,
                    te.`function`,
                    te.branch,
                    te.state,
                    te.date_of_joining,
                    te.cell_number,
                    te.business_vertical
                FROM `tabEmployee` te
                LEFT JOIN `tabEmployee Resignation` ter on te.name =ter.employee
                WHERE te.status = 'Resigned' 
                ORDER BY te.state ASC
            """
    data1 = frappe.db.sql(query1, as_dict=1)
    # print("===============================================",data1)
    html_heading_row =""""""
    years = None
    months = None
    tenture = ''
    for j in data1:
        doj = frappe.get_value("Employee", j['emp_code'] , 'date_of_joining')
        print("======================111=========================",doj)
        print("===============================================",type(doj))


        rlt = frappe.get_value("Employee", j['emp_code'] , 'resignation_letter_date')
        print("=====================222==========================",rlt)
        print("===============================================",type(rlt))
        
        

        if doj and rlt:
            difference = relativedelta(rlt, doj)
            years = difference.years
            print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>",years)
            months = difference.months
            print("<<<<<<<<<<<<<<<<<<<<",months)
            tenture = str(years) +' Years ' + str(months) + ' Months '
        else:
            tenture = ''
            years = None
            months = None
        


        html_heading_row += """
                                <tr>
                                    <th>%s</th>
                                    <th>%s</th>
                                    <th>%s</th>
                                    <th>%s</th>
                                    <th>%s</th>
                                    <th>%s</th>
                                    <th>%s</th>
                                    <th>%s</th>
                                    <th>%s</th>
                                    <th>%s</th>
                                    <th>%s</th>
                                    <th>%s</th>
                                  </tr>"""%(
                                            j['emp_code'],
                                            j['employee_name'],
                                            j['status'],
                                            j['company'],
                                            j['designation'],
                                            j['function'] or "",
                                            j['branch'],
                                            j['state'],
                                            j['date_of_joining'],
                                            tenture,
                                            j['cell_number'],
                                            j['business_vertical'],)
        # print("-------------------------------------",html_heading_row)

    html_heading = """ <br><br>
                <center class="t1" style="border:none">
                    <table width="100%" bgcolor="#fff" align="center" cellpadding="0" cellspacing="0" style="@import url('https://fonts.googleapis.com/css2?family=Roboto:ital,wght@0,500;1,400&display=swap');">
                       <tbody>
                            <table width="100%" style="border-collapse: collapse; font-family: 'Roboto', sans-serif;">

                                <tr style="background-color: lightblue">
                                      <th colspan="1" style="width:9%; border-bottom: 0; border-collapse: collapse; text-align: center; vertical-align: top; border-top: 1px solid black; border-left:1px solid black; border-bottom: 1px solid black;">
                                          Employee Code
                                      </th>
                                       <th colspan="1" style="width:8%; border-bottom: 0; border-collapse: collapse; text-align: center; vertical-align: top; border-top: 1px solid black; border-left: none; border-bottom: 1px solid black;">
                                          Employee Name
                                      </th>
                                       <th colspan="1" style="width:8%; border-bottom: 0; border-collapse: collapse; text-align: center; vertical-align: top; border-top: 1px solid black; border-left: none; border-bottom: 1px solid black;">
                                          Employee Status
                                      </th>
                                       <th colspan="1" style="width:10%; border-bottom: 0; border-collapse: collapse; text-align: center; vertical-align: top; border-top: 1px solid black; border-left: none; border-bottom: 1px solid black;">
                                          Entity
                                      </th>
                                       <th colspan="1" style="width:8%; border-bottom: 0; border-collapse: collapse; text-align: center; vertical-align: top; border-top: 1px solid black; border-left: none; border-bottom: 1px solid black;">
                                          Designation
                                      </th>
                                       <th colspan="1" style="width:10%; border-bottom: 0; border-collapse: collapse; text-align: center; vertical-align: top; border-top: 1px solid black; border-left: none; border-bottom: 1px solid black;">
                                          Function
                                      </th>
                                       <th colspan="1" style="width:5%; border-bottom: 0; border-collapse: collapse; text-align: center; vertical-align: top; border-top: 1px solid black; border-left: none; border-bottom: 1px solid black;">
                                          Branch
                                      </th>
                                      <th colspan="1" style="width:8%; border-bottom: 0; border-collapse: collapse; text-align: center; vertical-align: top; border-top: 1px solid black; border-left: none; border-bottom: 1px solid black;">
                                          State
                                      </th>
                                      <th colspan="1" style="width:10%; border-bottom: 0; border-collapse: collapse; text-align: center; vertical-align: top; border-top: 1px solid black; border-left: none; border-bottom: 1px solid black;">
                                          Date Of Joining
                                      </th>
                                      <th colspan="1" style="width:16%; border-bottom: 0; border-collapse: collapse; text-align: center; vertical-align: top; border-top: 1px solid black; border-left: none; border-bottom: 1px solid black;">
                                          Tenture at Vastu
                                      </th>
                                      <th colspan="1" style="width:10%; border-bottom: 0; border-collapse: collapse; text-align: center; vertical-align: top; border-top: 1px solid black; border-left: none; border-bottom: 1px solid black;">
                                          Mobile No.
                                      </th>
                                      <th colspan="1" style="width:12%; border-bottom: 0; border-collapse: collapse; text-align: center; vertical-align: top; border-top: 1px solid black; border-left: none; border-bottom: 1px solid black;">
                                          Business Vertical
                                      </th>{0}
                                  </tr>
                            </table>
                        </tbody>    
                    </table>
                </center>""".format(html_heading_row)

    html += html_heading
    return html

@frappe.whitelist()
def get_employee_data(user):
    if user:
        emp_list = frappe.get_all("Employee",filters={"user_id":user})
        emp_doc = frappe.get_doc("Employee",emp_list[0].name)
        if not emp_doc.emergency_phone_number:
            return 1, emp_doc


@frappe.whitelist()
def get_users_by_role(role):
    users_with_role = frappe.db.sql("""
        SELECT u.name, u.full_name
        FROM `tabUser` u
        JOIN `tabHas Role` hr ON u.name = hr.parent
        WHERE hr.role = %s AND u.enabled = 1 AND u.user_type = 'System User'
    """, (role,), as_dict=True)

    return [
        {
            "value": user.name,
            "label": f"{user.full_name or user.name} ({user.name})"
        } for user in users_with_role
    ]


@frappe.whitelist()
def bulk_reassign(doctype_name, docs, assignments):
    import json
    docs = json.loads(docs)
    assignments = json.loads(assignments)

    for docname in docs:
        doc = frappe.get_doc(doctype_name, docname)

        # L1 Manager
        if assignments.get("l1_check") and assignments.get("l1_manager"):
            full_name = frappe.db.get_value("User", assignments["l1_manager"], "full_name")
            if hasattr(doc, "l1_manager") and doc.l1_manager:
                doc.l1_manager = assignments["l1_manager"]
                if hasattr(doc, "l1_manager_name"):
                    doc.l1_manager_name = full_name
            elif hasattr(doc, "custom_l1_manager"):
                doc.custom_l1_manager = assignments["l1_manager"]
                if hasattr(doc, "custom_l1_manager_name"):
                    doc.custom_l1_manager_name = full_name

        # L2 Manager
        if assignments.get("l2_check") and assignments.get("l2_manager"):
            full_name = frappe.db.get_value("User", assignments["l2_manager"], "full_name")
            if hasattr(doc, "l2_manager") and doc.l2_manager:
                doc.l2_manager = assignments["l2_manager"]
                if hasattr(doc, "l2_manager_name"):
                    doc.l2_manager_name = full_name
            elif hasattr(doc, "custom_l2_manager"):
                doc.custom_l2_manager = assignments["l2_manager"]
                if hasattr(doc, "custom_l2_manager_name"):
                    doc.custom_l2_manager_name = full_name

        # HR Manager
        if assignments.get("hr_check") and assignments.get("hr_manager"):
            full_name = frappe.db.get_value("User", assignments["hr_manager"], "full_name")
            if hasattr(doc, "hr_manager") and doc.hr_manager:
                doc.hr_manager = assignments["hr_manager"]
                if hasattr(doc, "hr_manager_name"):
                    doc.hr_manager_name = full_name
            elif hasattr(doc, "custom_hr_manager"):
                doc.custom_hr_manager = assignments["hr_manager"]
                if hasattr(doc, "custom_hr_manager_name"):
                    doc.custom_hr_manager_name = full_name

        doc.save(ignore_permissions=True)

    frappe.db.commit()



@frappe.whitelist()
def get_policy_documents():
    site_url = frappe.utils.get_url()
    user = frappe.session.user

    # Get employee's company
    emp = frappe.get_all("Employee", filters={"user_id": user}, fields=["company"])
    company = emp[0].company if emp else None

    filters = {"is_active": 1}
    
    # Show all if no employee or no company
    if company:
        filters["company"] = ["in", ["Both", company]]
    else:
        filters["company"] = ["in", ["Both", "Vastu Housing Finance Corporation Limited", "Vastu Finserve India Private Limited"]]

    policies = frappe.get_all(
        "Policy Document",
        filters=filters,
        fields=["name", "policy_title", "policy_pdf", "company"]
    )

    for p in policies:
        if p.policy_pdf:
            if p.policy_pdf.startswith("/private/files/"):
                p.policy_pdf_url = f"{site_url}{p.policy_pdf}"
            elif p.policy_pdf.startswith("/files/"):
                p.policy_pdf_url = f"{site_url}{p.policy_pdf}"
            else:
                p.policy_pdf_url = f"{site_url}/files/{p.policy_pdf}"
    return policies

@frappe.whitelist()
def verify_policy_access(file):
    user = frappe.session.user
    if user == "Guest":
        return {"status": "denied"}

    # ✅ Allow Administrator or System Manager to view all
    if user == "Administrator" or "System Manager" in frappe.get_roles(user):
        return {"status": "allowed"}

    # Get user's company
    emp = frappe.get_all("Employee", filters={"user_id": user}, fields=["company"])
    company = emp[0].company if emp else None

    # Find matching Policy Document for the file
    file_name = file.split("/")[-1]
    policy = frappe.db.get_value(
        "Policy Document",
        {"policy_pdf": ["like", f"%{file_name}%"]},
        ["name", "company"]
    )

    if not policy:
        return {"status": "denied"}

    policy_company = policy[1] if isinstance(policy, tuple) else policy

    if policy_company in ["Both", company]:
        return {"status": "allowed"}
    else:
        return {"status": "denied"}


@frappe.whitelist()
def get_employee_for_session_user():
    user = frappe.session.user
    if user == "Administrator":
        return {"name": "Administrator", "employee_name": "Administrator"}
    
    emp = frappe.get_all("Employee", filters={"user_id": user}, fields=["name", "employee_name", "company"])
    return emp[0] if emp else None

def assign_role_profile_to_user(doc, method):
    if not doc.user_id:
        return  # No linked user

    # Determine role profile based on abbreviate
    role_profile = None
    if doc.abbreviates in ["FOS", "OFCR", "TR"]:
        role_profile = "Employee"
    elif doc.abbreviates == "SM":
        role_profile = "L1 Manager"
    else:
        role_profile = "L1/L2 Manager"
    # Update the User's role_profile_name
    user = frappe.get_doc("User", doc.user_id)
    user.role_profile_name = role_profile
    user.save(ignore_permissions=True)
    frappe.logger().info(f"Assigning role profile '{role_profile}' to user {doc.user_id}")


# import os
# import frappe
# from PIL import Image, ImageDraw, ImageFont

# def add_name_to_photo():
#     # Correct path without repeating 'vastu'
#     image_path = os.path.join(frappe.get_app_path('vastu'), 'anniversary1.jpg')
#     name = "Saumyaranjan Pati"
#     output_path = os.path.join(frappe.get_site_path(), 'public', 'output_card.jpg')

#     try:
#         img = Image.open(image_path)
#     except Exception as e:
#         frappe.throw(f"Failed to open image: {e}")

#     draw = ImageDraw.Draw(img)
#     font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
#     font = ImageFont.truetype(font_path, size=50)
#     text_position = (200, 400)
#     text_color = (255, 255, 255)
#     draw.text(text_position, name, fill=text_color, font=font)

#     img.save(output_path)
#     frappe.msgprint(f"Saved image to {output_path}")
@frappe.whitelist()
def get_employees( ):
    filter = {"status": "Active",
                "department": ["in", ["Sales - VHFCL", "Sales - VFIPL", "Collection - VHFCL", "Collection - VFIPL"]],
                "abbreviates": ["in", ["OFCR", "SM", "FOS", "TR"]]}
    
    data = frappe.get_all('Employee', filters=filter, 
    fields=["name as employee_id","first_name","middle_name","last_name","employee_name","salutation","status","department","designation","date_of_joining",
            "entity_date_of_joining","final_confirmation_date","date_of_birth","company_email","reports_to","reports_to_name",
            "l1_manager","custom_l2_manager_code","l2_manager_name","l2_manager","custom_hr_manager_code","hr_manager_name",
            "hr_manager","custom_abbreviation","exit_manager_name","exit_manager","city","state","zone","branch_name","relieving_date",
            "gender","grade","custom_probation_period","personal_email","cell_number","confirmation_status","company","business_vertical",
            "age","abbreviates","notice_number_of_days","branch"],
                          start=0, page_length=50000, order_by="name desc")
    
    return data

 


@frappe.whitelist()
def get_updated_employees(since=None):
    if not since:
        return {"error": "Missing required parameter: 'since' (format: YYYY-MM-DD HH:MM:SS)"}

    try:
        since_dt = get_datetime(since)
    except Exception:
        return {"error": "Invalid datetime format. Use 'YYYY-MM-DD HH:MM:SS'"}

    try:
        filters = {
            "modified": [">", since_dt],
            "status": "Active",
            "department": ["in", ["Sales - VHFCL", "Sales - VFIPL", "Collection - VHFCL", "Collection - VFIPL"]],
            "abbreviates": ["in", ["OFCR", "SM", "FOS", "TR"]]
        }

        employees = frappe.get_all(
            "Employee",
            filters=filters,
            fields=[
                "name as employee_id", "first_name", "middle_name", "last_name","employee_name", "salutation", "status",
                "department", "designation", "date_of_joining", "entity_date_of_joining",
                "final_confirmation_date", "date_of_birth", "company_email", "reports_to",
                "reports_to_name", "l1_manager", "custom_l2_manager_code", "l2_manager_name", "l2_manager",
                "custom_hr_manager_code", "hr_manager_name", "hr_manager", "custom_abbreviation",
                "exit_manager_name", "exit_manager", "city", "state", "zone", "branch_name",
                "relieving_date", "gender", "grade", "custom_probation_period", "personal_email",
                "cell_number", "confirmation_status", "company", "business_vertical", "age",
                "abbreviates", "notice_number_of_days", "branch", "modified"
            ],
            order_by="modified asc"
        )

        return {
            "updated_since": str(since_dt),
            "total": len(employees),
            "employees": employees
        }

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "get_updated_employees Error")
        return {"error": "An internal server error occurred."}

 

@frappe.whitelist()
def get_new_employees(since):
    """
    Fetch only newly created employees after a specific datetime.
    Example: since = '2025-07-20 00:00:00'
    """
    filters = {
        "status": "Active",
        "department": ["in", ["Sales - VHFCL", "Sales - VFIPL", "Collection - VHFCL", "Collection - VFIPL"]],
        "abbreviates": ["in", ["OFCR", "SM", "FOS", "TR"]],
        "creation": [">", since]
    }

    employees = frappe.get_all(
        'Employee',
        filters=filters,
        fields=[
            "name as employee_id", "first_name", "middle_name", "last_name","employee_name", "salutation", "status",
                "department", "designation", "date_of_joining", "entity_date_of_joining",
                "final_confirmation_date", "date_of_birth", "company_email", "reports_to",
                "reports_to_name", "l1_manager", "custom_l2_manager_code", "l2_manager_name", "l2_manager",
                "custom_hr_manager_code", "hr_manager_name", "hr_manager", "custom_abbreviation",
                "exit_manager_name", "exit_manager", "city", "state", "zone", "branch_name",
                "relieving_date", "gender", "grade", "custom_probation_period", "personal_email",
                "cell_number", "confirmation_status", "company", "business_vertical", "age",
                "abbreviates", "notice_number_of_days", "branch","creation"
        ],
        order_by="creation desc"
    )

    return employees


# @frappe.whitelist()
# def mybiz_employee_list(api_key, datasetKey, last_modified):
#     data = frappe.local.form_dict

#     if frappe.session.user != "api23@vastuhfc.com":
#         frappe.throw("Unauthorized user")

#     # Get API settings from single DocType
#     api_settings = frappe.get_single("MyBiz API Settings")

#     if data.api_key != api_settings.api_key_for_mmt:
#         return {"status": 0, "error": "Invalid API key"}

#     last_modified = get_datetime(data.last_modified)
#     dataset_key = data.datasetKey
#     filters = {}

#     if dataset_key == api_settings.dataset_key_active:
#         filters = {
#             "status": ["in", ["Active", "Resigned"]],
#             "modified": [">", last_modified]
#         }
#     elif dataset_key == api_settings.dataset_key_inactive:
#         filters = {
#             "status": "Inactive",
#             "modified": [">", last_modified]
#         }
#     else:
#         return {"status": 0, "error": "Invalid datasetKey provided."}

    # employees = frappe.db.sql("""
    #     SELECT
    #         name AS employee_id,
    #         first_name,
    #         last_name,
    #         gender,
    #         department AS department_name,
    #         designation AS designation_name,
    #         l1_manager AS direct_manager_email,
    #         company_email AS company_email_id,
    #         cell_number AS office_mobile_no,
    #         custom_travel_grade AS grade,
    #         l1_manager AS l1_manager_email,
    #         l2_manager AS l2_manager_email,
    #         state,
    #         branch_name,
    #         CASE 
    #             WHEN company = 'Vastu Housing Finance Corporation Limited' THEN 'VHFCL'
    #             WHEN company = 'Vastu Finserve India Private Limited' THEN 'VFIPL'
    #             ELSE company
    #         END AS cost_center
    #     FROM `tabEmployee`
    #     WHERE status {status_filter} AND modified > %(last_modified)s
    # """.format(
    #     status_filter="IN ('Active', 'Resigned')" if dataset_key == api_settings.dataset_key_active else "= 'Inactive'"
    # ), {
    #     "last_modified": last_modified
    # }, as_dict=True)


#     return {
#         "status": 1,
#         "message": "Successfully loaded all employees data",
#         "employee_data": employees
#     }



@frappe.whitelist(allow_guest=True)
def mybiz_employee_list(api_key=None, datasetKey=None, last_modified=None):
    data = frappe.local.form_dict

    # Validate user
    if frappe.session.user != "api23@vastuhfc.com":
        frappe.local.response["status"] = 0
        frappe.local.response["error"] = "Unauthorized user"
        return

    # Get API settings
    api_settings = frappe.get_single("MyBiz API Settings")

    # Validate API key
    if data.get("api_key") != api_settings.api_key_for_mmt:
        frappe.local.response["status"] = 0
        frappe.local.response["error"] = "Invalid API key"
        return

    # Validate and parse parameters
    if not data.get("datasetKey") or not data.get("last_modified"):
        frappe.local.response["status"] = 0
        frappe.local.response["error"] = "Missing required parameters (datasetKey, last_modified)"
        return

    last_modified = get_datetime(data.get("last_modified"))
    dataset_key = data.get("datasetKey")

    # Define SQL condition
    if dataset_key == api_settings.dataset_key_active:
        status_filter = "IN ('Active', 'Resigned')"
    elif dataset_key == api_settings.dataset_key_inactive:
        status_filter = "= 'Inactive'"
    else:
        frappe.local.response["status"] = 0
        frappe.local.response["error"] = "Invalid datasetKey provided."
        return

    # Fetch employee data
    employees = frappe.db.sql(f"""
        SELECT
            name AS employee_id,
            first_name,
            last_name,
            gender,
            department AS department_name,
            designation AS designation_name,
            l1_manager AS direct_manager_email,
            company_email AS company_email_id,
            cell_number AS office_mobile_no,
            custom_travel_grade AS grade,
            l1_manager AS l1_manager_email,
            'satish@vastuhfc.com' AS l2_manager_email,
            state,
            branch_name,
            CASE 
                WHEN company = 'Vastu Housing Finance Corporation Limited' THEN 'VHFCL'
                WHEN company = 'Vastu Finserve India Private Limited' THEN 'VFIPL'
                ELSE company
            END AS cost_center
        FROM `tabEmployee`
        WHERE status {status_filter} AND modified > %(last_modified)s
    """, {"last_modified": last_modified}, as_dict=True)

    # Build final response (exact expected structure)
    frappe.local.response["status"] = 1
    frappe.local.response["message"] = "Successfully loaded all employees data"
    frappe.local.response["employee_data"] = employees



from frappe.auth import LoginManager
from frappe import conf

@frappe.whitelist(allow_guest=True)
def mybiz_employee_list2():
    data = frappe.local.form_dict

    try:
        # Step 1: Authenticate user
        login_manager = LoginManager()
        login_manager.authenticate(data.usr, data.pwd)
        login_manager.post_login()

        # Step 2: Validate API Key
        if data.api_key != conf.get("api_key_for_mmt"):
            return {"status": 0, "error": "Invalid API key"}

        # Step 3: Validate datasetKey and set filters
        last_modified = get_datetime(data.last_modified)
        dataset_key = data.datasetKey
        filters = {}

        if dataset_key == conf.get("dataset_key_active"):
            filters = {
                "status": ["in", ["Active", "Resigned"]],
                "modified": [">", last_modified]
            }
        elif dataset_key == conf.get("dataset_key_inactive"):
            filters = {
                "status": "Inactive",
                "modified": [">", last_modified]
            }
        else:
            return {"status": 0, "error": "Invalid datasetKey provided."}

        # Step 4: Fetch employee data
        employees = frappe.get_all(
            "Employee",
            fields=[
                "name as employee_id",
                "first_name",
                "last_name",
                "gender",
                "department as department_name",
                "designation as designation_name",
                "company_email as company_email_id",
                "cell_number as office_mobile_no",
                "custom_travel_grade as grade",
                "l1_manager as direct_manager_email",
                "l1_manager as l1_manager_email",
                "l2_manager as l2_manager_email"
            ],
            filters=filters
        )

        # Step 5: Return response
        return {
            "status": 1,
            "message": "Successfully loaded all employees data",
            "employee_data": employees
        }

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "MMT Employee API Error")
        return {
            "status": 0,
            "error": f"An error occurred: {str(e)}"
        }

import json
import base64
import frappe
import requests
from frappe.auth import LoginManager
from frappe.utils.password import get_decrypted_password
from frappe import _
from urllib.parse import unquote


@frappe.whitelist(allow_guest=True)
def login_via_zoho(code: str, state: str = None):
    provider_name = "zoho"
    social_login_key = frappe.get_doc("Social Login Key", provider_name)

    client_id = social_login_key.client_id
    client_secret = get_decrypted_password("Social Login Key", provider_name, "client_secret", False)

    # Make sure this URI matches the redirect URI set in Zoho Developer Console
    redirect_uri = "https://vastu.frappe.cloud/api/method/vastu.api.login_via_zoho"

    # Exchange code for access token
    token_url = "https://accounts.zoho.in/oauth/v2/token"
    data = {
        "grant_type": "authorization_code",
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": redirect_uri,
        "code": code
    }

    token_response = requests.post(token_url, data=data)

    try:
        token_info = token_response.json()
    except Exception:
        frappe.log_error(token_response.text, "Zoho Token JSON Decode Error")
        frappe.throw(_("Zoho token response is not valid JSON."))

    access_token = token_info.get("access_token")
    if not access_token:
        frappe.log_error(token_info, "No Access Token in Zoho Response")
        frappe.throw(_("No access token received from Zoho."))

    # Fetch user info
    user_info_url = "https://accounts.zoho.in/oauth/user/info"
    headers = {
        "Authorization": f"Zoho-oauthtoken {access_token}"
    }

    user_response = requests.get(user_info_url, headers=headers)
    try:
        user_info = user_response.json()
    except Exception:
        frappe.log_error(user_response.text, "Zoho User Info JSON Decode Error")
        frappe.throw(_("Failed to parse Zoho user info response."))

    email = user_info.get("Email") or user_info.get("email")
    first_name = user_info.get("First_Name") or "Zoho"
    last_name = user_info.get("Last_Name") or ""

    if not email:
        frappe.throw(_("Could not retrieve user email from Zoho"))

    # Create user if doesn't exist
    if not frappe.db.exists("User", email):
        user = frappe.get_doc({
            "doctype": "User",
            "email": email,
            "first_name": first_name,
            "last_name": last_name,
            "enabled": 1,
            "new_password": frappe.generate_hash(),
            "send_welcome_email": 0
        })
        user.insert(ignore_permissions=True)
        frappe.db.commit()

    # Log the user in
    login_manager = LoginManager()
    login_manager.login_as(email)

    # Determine redirect URL from state
    redirect_url = "/app"  # Default fallback
    if state:
        try:
            state_decoded = base64.b64decode(unquote(state)).decode("utf-8")
            state_json = json.loads(state_decoded)
            redirect_url = state_json.get("redirect_to", redirect_url)
        except Exception:
            frappe.log_error(frappe.get_traceback(), "OAuth State Decode Failed")

    # Perform server-side redirect
    frappe.local.response["type"] = "redirect"
    frappe.local.response["location"] = redirect_url
