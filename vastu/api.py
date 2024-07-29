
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
        print(x)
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

# @frappe.whitelist(methods = ["POST"])
# def mark_attendance(data = None):
#     try:
#         user = frappe.session.user
        
#         data = json.loads(frappe.request.data)

#         emp_id = frappe.db.get_value('Employee',{'user_id':str(user)}, 'employee')

#         for d in data.values():
#             if d == emp_id:
#                 emp_company = frappe.db.get_value('Employee', {'user_id':str(user)},'company')

#                 api_key = frappe.db.get_value('User', {'email':user}, 'api_key')

#                 api_secret = frappe.utils.password.get_decrypted_password("User", user, fieldname='api_secret')

#                 site_url = frappe.utils.get_url()

#                 url = f"{site_url}/api/method/vastu.api.mark_attendance"

#                 keys = 'token {0}:{1}'.format(api_key,api_secret)
                
#                 headers = {
#                     'contentType':'application/json',
#                     'charset': 'utf-8',
#                     'Authorization': keys
#                 }
                
#                 check_attendance = frappe.db.sql("""SELECT name from `tabAttendance` where employee = '{0}' and docstatus = 1 and attendance_date = CURRENT_DATE() """.format(emp_id), as_dict=1)


#                 if check_attendance:
#                     data = {'Note':'Attendance is already marked.'}
#                     response = requests.post(url,json=data, headers=headers)
#                     if response.status_code == 200:
#                         return {"status_code":200, "success":True, "error":"", "data":{"Note":"Attendance is already marked"}}
#                     else:
#                         pass
#                 else:
#                     attendance = frappe.new_doc("Attendance")
#                     attendance.employee = emp_id
#                     attendance.company = emp_company
#                     attendance.attendance_date = getdate(nowdate())
#                     attendance.status = 'Present'
#                     attendance.shift = 'Normal'
#                     attendance.save(ignore_permissions=True)
#                     frappe.db.commit()
#                     attendance.submit()
#                     if attendance.name != None:
#                         response = requests.post(url,json=data, headers=headers)
#                         return {"status_code":200, "success":True, "error":"", "data":{"Note":"Attendance is marked", "reference Id":attendance.name}}
#                     else:
#                         pass
#             else:
#                 return {"error":"User is not matching with employee company ID"}
#     except Exception as e:
#         raise e


    
    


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


@frappe.whitelist(methods = ["POST"])
def employees_checkin(data=None):
    try:
        get_timezone = frappe.db.get_single_value('System Settings', 'time_zone') or 'Asia/Kolkata'
        todays_datetime = datetime.now(timezone(get_timezone)).strftime('%Y-%m-%d %H:%M:%S')
        data = json.loads(frappe.request.data)

        emp_company = frappe.db.get_value('Employee',{'name':data['emp_id']},'company')

        user = frappe.db.get_value('Employee', {'name':data['emp_id']}, 'user_id')

        
        if user:
            data['username'] = user
            token=generate_token(data)
            shift = frappe.db.get_value('Employee', {'name':data['emp_id']},'default_shift')

            api_key = frappe.db.get_value('User', {'email':user}, 'api_key')

            api_secret = frappe.utils.password.get_decrypted_password("User", user, fieldname='api_secret')

            site_url = frappe.utils.get_url()

            url = f"{site_url}/api/method/vastu.api.employees_checkin"

            keys = 'token {0}:{1}'.format(api_key,api_secret)
            
            headers = {
                'contentType':'application/json',
                'charset': 'utf-8',
                'Authorization': keys
            }

            if data['Punch Type'] == 'IN':
                get_employee_checkin = frappe.db.sql("""SELECT name from `tabEmployee Checkin` where employee = '{0}' and log_type = 'IN' and date(time) = CURRENT_DATE() """.format(data['emp_id']))

                if get_employee_checkin:
                    return {"status_code":200, "success":True, "error":"", "data":{"Note":"Checkin is already marked"}}
                else:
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
                        return {"status_code":200, "success":True, "error":"", "data":{"Refeence ID":employee_checkin.name}}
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
                return {"error":"Punch Type is not correct"}
        else:
            return {'Error':"Please create user id of employee:{0}".format(data['emp_id'])}
    except Exception as e:
        raise e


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
    try:
        data = json.loads(frappe.request.data)
        create_employee = frappe.new_doc('Employee')
        create_employee.naming_series = "HR-EMP-"
        create_employee.company = "Vastu Housing Finance Corporation Limited"

        if data['date_of_birth']:
            create_employee.date_of_birth = data['date_of_birth'] 
        else:
            return {"status_code":401, "success":False, "error":"Invalid date of birth/date of birth not found"}
        
        if data['first_name']:
            create_employee.first_name = data['first_name']
        else:
            return {"status_code":401, "success":False, "error":"Invalid first name/first name not found"}

        if data['gender']:
            create_employee.gender = data['gender']
        else:
            return {"status_code":401, "success":False, "error":"Invalid gender/gender not found"}
        
        if data['date_of_joining']:
            create_employee.date_of_joining = data['date_of_joining']
        else:
            return {"status_code":401, "success":False, "error":"Invalid date of joining/date of joining not found"}
        
        if data['name_as_per_aadhar']:
            create_employee.name_as_per_aadhar = data['name_as_per_aadhar'] 
        else:
            return {"status_code":401, "success":False, "error":"Invalid name as per aadhar/name as per aadhar not found"}
        
        if data['status']:
            create_employee.status = data['status']
            create_employee.save(ignore_permissions=True)
            if create_employee.name != None:
                return {"status_code":200, "success":True, "error":"", "data":{"Refeence ID":create_employee.name}}
            else:
                return {"status_code":401, "success":False, "error":""}
        else:
            return {"status_code":401, "success":False, "error":"Invalid status/status not found"}
    except Exception as e:
        raise e


@frappe.whitelist(allow_guest=True, methods = ["GET"])
def employee_updation(data=None):
    print('dddddddddddddddddddddddd', data)
    return {"status_code":200, "success":True}
    # try:
    #     field_list = ['confirmation_status', 'l1_manager_code', 'gender', 'notice_period', 'workcenter', 'designation_name', 'hr_manager_code', 'esi_applicableOnOT', 'pf_applicable', 'citizenship', 'nps_no', 'disability_type', 'mother_tongue', 'employee_category_type', 'is_disabled', 'offered_date', 'unitname', 'employee_type', 'branch_address', 'is_whatsapp_no', 'esi_number', 'pf_account_number', 'employee_code', 'contract_end_date', 'first_name', 'group_doj', 'religion', 'confirmation_date', 'pan_no', 'org_unit2', 'personal_email', 'probation_period', 'fathers_name', 'aadhar_number', 'employment_type', 'l2_manager_code', 'l1_manager_name', 'employment_status', 'date_of_relieving', 'branch_number', 'work_site_name', 'marital_status', 'last_name', 'birth_date', 'blood_group', 'l2_manager_name', 'disability_percentage', 'work_site4', 'work_site5', 'uan_number', 'title', 'middle_name', 'official_mail_id', 'org_unit3', 'org_unit4', 'functional_manager_code', 'hr_manager_name', 'employee_name', 'area_code', 'spoke_person', 'job_role']

    #     get_employees = frappe.db.sql("""SELECT name from `tabEmployee` where modified > (now() - interval 30 minute)""", as_dict =1)
    #     data = json.loads(frappe.request.data)
    #     if data['employee_id']:
    #         get_doc = frappe.get_doc('Employee', str(data['employee_id']))
    #         if get_doc:
    #             emp_dict = {}
    #             emp_dict['confirmation_status'] = get_doc.confirmation_status
    #             emp_dict['l1_manager_code'] = get_doc.reports_to
    #             emp_dict['gender'] = get_doc.gender
    #             emp_dict['notice_period'] = get_doc.notice_number_of_days
    #             emp_dict['workcenter'] = get_doc.business_vertical
    #             emp_dict['designation_name'] = get_doc.designation
    #             emp_dict['hr_manager_code'] = get_doc.custom_hr_manager_code
    #             emp_dict['esi_applicableOnOT'] = get_doc.esic_applicable
    #             emp_dict['pf_applicable'] = get_doc.pf_applicable
    #             emp_dict['citizenship'] = get_doc.custom_citizenship
    #             emp_dict['nps_no'] = get_doc.nps_account_number
    #             emp_dict['disability_type'] = get_doc.type_of_disability
    #             emp_dict['mother_tongue'] = get_doc.custom_mother_tongue
    #             emp_dict['employee_category_type'] =get_doc.abbreviates
    #             emp_dict['is_disabled'] = get_doc.is_disabled
    #             emp_dict['offered_date'] = get_doc.scheduled_confirmation_date
    #             emp_dict['unitname'] = get_doc.sub_function
    #             emp_dict['employee_type'] = get_doc.custom_is_geo_fencings
    #             emp_dict['branch_address'] = get_doc.custom_branch_address
    #             emp_dict['is_whatsapp_no'] = get_doc.custom_is_whatsapp_no
    #             emp_dict['esi_number'] = get_doc.esi_number
    #             emp_dict['pf_account_number'] = get_doc.provident_fund_account
    #             emp_dict['employee_code'] = get_doc.name
    #             emp_dict['contract_end_date'] = get_doc.contract_end_date
    #             emp_dict['first_name'] = get_doc.first_name
    #             emp_dict['group_doj'] = get_doc.date_of_joining
    #             emp_dict['religion'] = get_doc.custom_religion
    #             emp_dict['confirmation_date'] = get_doc.final_confirmation_date
    #             emp_dict['pan_no'] = get_doc.pan_number
    #             emp_dict['org_unit2'] = get_doc.company
    #             emp_dict['personal_email'] = get_doc.personal_email
    #             emp_dict['probation_period'] = get_doc.custom_probation_period
    #             emp_dict['fathers_name'] = get_doc.fathers_name
    #             emp_dict['aadhar_number'] = get_doc.aadhar_number
    #             emp_dict['employment_type'] = get_doc.employment_type
    #             emp_dict['l2_manager_code'] = get_doc.custom_l2_manager_code
    #             emp_dict['l1_manager_name'] = get_doc.reports_to_name
    #             emp_dict['employment_status'] = get_doc.status
    #             emp_dict['date_of_relieving'] = get_doc.relieving_date
    #             emp_dict['branch_number'] = get_doc.custom_branch_code
    #             emp_dict['work_site_name'] = get_doc.branch
    #             emp_dict['marital_status'] = get_doc.marital_status
    #             emp_dict['last_name'] = get_doc.last_name
    #             emp_dict['birth_date'] = get_doc.date_of_birth
    #             emp_dict['blood_group'] = get_doc.blood_group
    #             emp_dict['l2_manager_name'] = get_doc.l2_manager_name
    #             emp_dict['disability_percentage'] = get_doc.custom_percentage_of_disability
    #             emp_dict['work_site4'] = get_doc.zone
    #             emp_dict['work_site5'] = get_doc.state
    #             emp_dict['uan_number'] = get_doc.uan_number
    #             emp_dict['title'] = get_doc.salutation
    #             emp_dict['middle_name'] = get_doc.middle_name
    #             emp_dict['official_mail_id'] = get_doc.company_email
    #             emp_dict['org_unit3'] = get_doc.department
    #             emp_dict['org_unit4'] = get_doc.sub_department
    #             emp_dict['functional_manager_code'] = get_doc.exit_manager
    #             if get_doc.marriage_date:
    #                 emp_dict['marriage_date'] = get_doc.marriage_date

    #             emp_dict['hr_manager_name'] = get_doc.hr_manager_name
    #             emp_dict['employee_name'] = get_doc.employee_name
    #             emp_dict['area_code'] = get_doc.area
    #             emp_dict['spoke_person'] = get_doc.spoke
    #             emp_dict['job_role'] = get_doc.state_bifurcation
                
    #             if emp_dict:
    #                 keysList = list(emp_dict.keys())
    #                 print('11111111111111111111', keysList)
    #                 return {"status_code":200, "success":True, "data":emp_dict}
    #             else:
    #                 return {"status_code":500, "success":False, "error":"No employee data available!"}
    #         else:
    #             return {"status_code":500, "success":False, "error":"No employee record found!"}
    #     else:
    #         return {"status_code":401, "success":False, "error":"Employee id not found"}
    # except Exception as e:
    #     raise e



@frappe.whitelist(allow_guest=True)
def get_esign_success_data(docid, status=None, digio_doc_id=None, message=None):
    print("............data.............",frappe.form_dict['docid'])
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
        print("............e_sign_completed.................",eDoc.e_sign_completed)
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
        print(".........email.......",appointment_latter_doc.custom_email_address)


@frappe.whitelist(methods=['POST'], allow_guest=True)
def custom_generate_keys(data = None):
    get_users = frappe.db.sql("""SELECT name from `tabUser` where api_key is NULL and api_secret is NULL limit 100""", as_dict=1)
    
    get_user_list = [item.name for item in get_users]

    try:
        if get_users:
            for i in get_user_list:
                get_api_secret = generate_keys(i)
                print('hhhhhhhhhhhhhh', get_api_secret)
        else:
            pass
    except Exception as e:
        frappe.log_error("Error while create stock inward", e)
