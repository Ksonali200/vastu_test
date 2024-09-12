
from dataclasses import fields
import frappe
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
                        sender = 'anjukakran999@gmail.com',
                        message=msg,
                        subject = "Notification: Employee Absent",
                        now=True,
                        )


# login API
@frappe.whitelist(allow_guest=True)
def login(data=None):
    data = json.loads(frappe.request.data)
    
    site_url = frappe.utils.get_url()

    url = f"{site_url}/api/method/login"
    
    response=requests.post(url, data={"usr":data.get("username"), "pwd":data.get("password")})
    if response.status_code == 200:
        response_text = json.loads(response.text)
        token=generate_token(data)      
        response_text["Authorization"] = token.get("Authorization")
        response_text["email_id"] = frappe.db.get_value("User", data.get("username"), "email")
        # response_text["sid"] = frappe.session.sid
        if "System Manager" in frappe.get_roles(data.get("username")) :
            response_text["role_profile_name"] = "Administrator"
        else:
            response_text["role_profile_name"] = frappe.db.get_value('User', data.get("username"), "role_profile_name")
        response_text["user_id"] = frappe.db.get_value("User Details",{"user_email":data.get("username")},"name")
        
        return {"status_code":200, "success":True, "error":"", "data":response_text}
    else:
        return {"status_code":401, "success":False, "error":"Invalid Username or Password"}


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
    pass
    # try:
    #     if frappe.request.method == "POST":
    #         get_timezone = frappe.db.get_single_value('System Settings', 'time_zone') or 'Asia/Kolkata'
            
    #         todays_datetime = datetime.now(timezone(get_timezone)).strftime('%Y-%m-%d %H:%M:%S')
    #         todays_date = date.today()
            
    #         data = json.loads(frappe.request.data)

    #         if frappe.db.exists('Employee', {'name':data['emp_id'], 'status':['in', ['Active','Resigned']]}):
    #             datetime_object = datetime.strptime(data['Punch Time'], '%Y-%m-%d %H:%M:%S')

    #             emp_holiday_list = frappe.db.get_value('Employee', {'name':data['emp_id']}, 'holiday_list')

    #             if emp_holiday_list:
    #                 get_holidays = frappe.db.sql("""SELECT holiday_date from `tabHoliday` where parent = '{0}' """.format(emp_holiday_list), as_dict=1)
                    
    #                 get_holiday_list = [(item.holiday_date) for item in get_holidays]

    #                 if datetime_object.date() > todays_date:
    #                     return {'Error':"You can not submit employe checkin of future dates for employee:{0}".format(data['emp_id'])}
    #                 elif datetime_object.date() in get_holiday_list:
    #                     return {'Error':'You can not checkin/checkout on holiday!'}
    #                 else:
    #                     emp_company = frappe.db.get_value('Employee',{'name':data['emp_id'], 'status':['in',['Active','Resigned']]},'company')

    #                     if emp_company:
    #                         user = frappe.db.get_value('Employee', {'name':data['emp_id']}, 'user_id')

    #                         if user:
    #                             data['username'] = user
    #                             shift = frappe.db.get_value('Employee', {'name':data['emp_id']},'default_shift')

    #                             api_key = frappe.db.get_value('User', {'email':user}, 'api_key')

    #                             api_secret = frappe.utils.password.get_decrypted_password("User", user, fieldname='api_secret')

    #                             site_url = frappe.utils.get_url()

    #                             url = f"{site_url}/api/method/vastu.api.employees_checkin"

    #                             keys = 'token {0}:{1}'.format(api_key,api_secret)

    #                             if keys:
    #                                 headers = {
    #                                     'contentType':'application/json',
    #                                     'charset': 'utf-8',
    #                                     'Authorization': keys
    #                                 }

    #                                 if data['Punch Type'] == 'IN':
    #                                     get_employee_checkin = frappe.db.sql("""SELECT name, time from `tabEmployee Checkin` where employee = '{0}' and log_type = 'IN' and date(time) = '{1}' """.format(data['emp_id'], datetime_object.date()))


    #                                     if get_employee_checkin:
    #                                         date1 = (get_employee_checkin[0][1]).date()
    #                                         if datetime_object.date() == date1:
    #                                             return {"status_code":200, "success":True,"data":{"Note":"Checkin is already marked"}}
    #                                         else:
    #                                             employee_checkin = frappe.new_doc("Employee Checkin")
    #                                             employee_checkin.employee = data['emp_id']
    #                                             employee_checkin.time = data['Punch Time']
    #                                             employee_checkin.log_type = data['Punch Type']
    #                                             employee_checkin.shift = str(shift)
    #                                             employee_checkin.save(ignore_permissions=True)
    #                                             frappe.db.commit()
    #                                             if employee_checkin.name != 'None':
    #                                                 get_doc = frappe.get_doc('Employee Checkin', employee_checkin.name)
    #                                                 get_doc.fetch_shift()
    #                                                 get_doc.reload()
    #                                                 return {"status_code":200, "success":True,"data":{"Refeence ID":employee_checkin.name}}
    #                                             else:
    #                                                 pass    
    #                                     else:
    #                                         employee_checkin = frappe.new_doc("Employee Checkin")
    #                                         employee_checkin.employee = data['emp_id']
    #                                         employee_checkin.time = data['Punch Time']
    #                                         employee_checkin.log_type = data['Punch Type']
    #                                         employee_checkin.shift = str(shift)
    #                                         employee_checkin.save(ignore_permissions=True)
    #                                         frappe.db.commit()
    #                                         if employee_checkin.name != 'None':
    #                                             get_doc = frappe.get_doc('Employee Checkin', employee_checkin.name)
    #                                             get_doc.fetch_shift()
    #                                             get_doc.reload()
    #                                             return {"status_code":200, "success":True,"data":{"Refeence ID":employee_checkin.name}}
    #                                         else:
    #                                             pass    
    #                                 elif data['Punch Type'] == 'OUT':
    #                                     employee_checkout = frappe.new_doc("Employee Checkin")
    #                                     employee_checkout.employee = data['emp_id']
    #                                     employee_checkout.time = data['Punch Time']
    #                                     employee_checkout.log_type = 'OUT'
    #                                     employee_checkout.shift = str(shift)
    #                                     employee_checkout.save(ignore_permissions=True)
    #                                     frappe.db.commit()
    #                                     if employee_checkout.name != 'None':
    #                                         get_doc = frappe.get_doc('Employee Checkin', employee_checkout.name)
    #                                         get_doc.fetch_shift()
    #                                         get_doc.reload()
    #                                         return {"status_code":200, "success":True, "error":"", "data":{"Refeence ID":employee_checkout.name}}
    #                                     else:
    #                                         pass
    #                                 else:
    #                                     return {"error":"Punch Type is not correct"}
    #                             else:
    #                                 return {'Error':"Please generate keys for employee:{0}".format(data['emp_id'])}
    #                         else:
    #                             return {'Error':"Please create user id of employee:{0}".format(data['emp_id'])}
    #                     else:
    #                         return {'success':True ,'data':'This is inactive employee'}
    #             else:
    #                 return {'Success':True, 'Message':'Please set holiday list for employee {0}'.format(data['emp_id'])}
    #         else:
    #             return {'Error':'Employee ID is incorrect or the employee ID is inactive!'}
    # except Exception as e:
    #     raise e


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
    
            site_url = frappe.utils.get_url()

            url = f"{site_url}/api/method/login"
            
            response=requests.post(url, data={"usr":data.get("username"), "pwd":data.get("password")})

            if response.status_code == 200:
                get_emp = frappe.db.sql("""SELECT data, docname from `tabVersion` where ref_doctype = 'Employee' and creation >= (now() - interval 2 day)""", as_dict=1)
                get_new_emp = frappe.db.sql("""SELECT * from `tabEmployee` where creation > (now() - interval 2 day) """, as_dict =1)

                if get_new_emp:
                    for row in get_new_emp:
                        row.update({'Action':'Create'})

                if len(get_emp) != 0:
                    for row in get_emp:
                        data = json.loads(row['data'])
                        for i in data['changed']:
                            if i[0] == 'sent_confirmation' and i[1] == 0 and i[2] == 1:
                                data1 = json.loads(row['data'])
                                get_data = frappe.db.get_list('Employee', filters={'name':row.get('docname')}, fields=['*'])
                                data1.update({'changed':get_data})
                                row['data'] = data1
                                row.update({'Action':'Create'})
                            else:
                                row.update({'Action':'Update'})
                    get_emp.append(get_new_emp)
                    return {"status_code":200, "success":True, 'Emp_data':get_emp}
                elif len(get_new_emp) != 0 and len(get_emp) == 0:
                    return {"status_code":200, "success":True, 'Emp_data':get_new_emp}
                else:
                    return {'status_code':200, "success":True, 'Emp_data':'There is no data available'}
            else:
                return {'status_code':500, 'message':'Invalid login credentials'}
        else:
            return {'status_code':400, "success":False, 'message':'This is POST API'}
    except Exception as e:
        frappe.log_error("Error while getting employee updates", e)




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
								sender = "anjukakran999@gmail.com", 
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

