import frappe
from hrms.hr.doctype.appointment_letter.appointment_letter import AppointmentLetter
from frappe.utils.pdf import get_pdf, cleanup
import requests
import json
import base64
import os
from PyPDF2 import PdfFileMerger
from frappe.model.naming import make_autoname



def autoname(doc,method):
    prefix = "ALV_"+doc.custom_employee+".#"
    x = make_autoname(prefix)[0:-1]
    doc.name = x



@frappe.whitelist()
def get_job_applicant(custom_employee):
    onbording_list = frappe.get_all("Employee Onboarding", filters={'employee':custom_employee})
    for i in onbording_list:
        onbording_doc = frappe.get_doc("Employee Onboarding" , i.name)
        return onbording_doc.job_applicant



@frappe.whitelist()
def esign_process(doc):
    digio_setting = frappe.get_single("Digio Setting")
    appointment_latter_doc = frappe.get_doc("Appointment Letter", doc)
    job_applicant_doc = frappe.get_doc("Job Applicant", appointment_latter_doc.job_applicant)
    if digio_setting.select_mode == "Sendbox":
        URL = digio_setting.sandbox_url
        TOKEN = digio_setting.snadbox_token
    if digio_setting.select_mode == "Production":
        URL = digio_setting.production_url
        TOKEN = digio_setting.production_token
    identifier = job_applicant_doc.phone_number
    name = appointment_latter_doc.applicant_name

    merged_file = prepare_mr_esign(appointment_latter_doc)
    file = merged_file
    files = [
        ('file', ('test.pdf', open(file, 'rb'), 'application/pdf'))
    ]
  

    headers = {
                'authorization': TOKEN
             }

    payload = {
                "request": '{"signers": [{"identifier":' + identifier + ',"name":"' + name + '","sign_type": "aadhaar","reason": "Document Verification"}],"expire_in_days": 10,"display_on_page": "all"}'
              }
    
    try:
        print(headers)
        print(payload)
        response = requests.request("POST",URL, headers=headers, data=payload, files=files)
        print(response)
        text = ""
        new_json = json.loads(response.text)
        print(new_json)
        text += str(new_json)
        response.raise_for_status()
        # new_json =  {
        #             'id': 'DID24070307394382825DREWYFQ7TR4K', 
        #             'is_agreement': True, 
        #             'agreement_type': 'outbound', 
        #             'agreement_status': 'requested', 
        #             'file_name': 'test.pdf', 
        #             'created_at': '2024-07-03 07:39:43', 
        #             'self_signed': False, 
        #             'self_sign_type': 'aadhaar', 
        #             'no_of_pages': 2, 
        #             'signing_parties': [
        #                 {'name': 'Pankaj Sharam', 
        #                  'status': 'requested', 
        #                  'type': 'self', 
        #                  'signature_type': 'aadhaar', 
        #                  'identifier': '9737538995', 
        #                  'reason': 'Document Verification', 
        #                  'expire_on': '2024-07-13 23:59:59'
        #                  }], 
        #             'sign_request_details': {
        #                 'name': 'Vastu Finserve India Private Limited', 
        #                 'requested_on': '2024-07-03 07:39:44', 
        #                 'expire_on': '2024-07-13 23:59:59', 
        #                 'identifier': 'it@vastufinserve.com', 
        #                 'requester_type': 'org'
        #                 }, 
        #             'channel': 'api', 
        #             'other_doc_details': {'web_hook_available': True}, 'attached_estamp_details': {}}

        # NEED TO CREATE NEW DOC FOR ESIGN
        esignDoc = frappe.new_doc("E sign Request")
        esignDoc.reference_doctype = "Appointment Letter"
        esignDoc.reference_doc = appointment_latter_doc.name
        esignDoc.digio_doc_id = new_json["id"]
        esignDoc.identifier = identifier
        esignDoc.reponse_json = str(new_json)
        esignDoc.insert(ignore_permissions=True)
        return "sandbox", new_json["id"], identifier, 1
       
    except requests.HTTPError as e:
        print(e)
        return 0, 0, 0, 0
    except Exception as e:
        print(e)
        return 0, 0, 0, 0



def prepare_mr_esign(appointment_latter_doc):
    digio_setting = frappe.get_single("Digio Setting")
    html = frappe.get_print("Appointment Letter", appointment_latter_doc.name, 'Appointment Letter', doc=appointment_latter_doc, no_letterhead = True)
    frappe.local.response.filename = "{name}.pdf".format(
        name=appointment_latter_doc.name.replace(" ", "-").replace("/", "-")
    )
    filecontent = get_pdf(html)
    print(filecontent)
    setting_temp_path = digio_setting.file_path
    print("...........setting_temp_path.............",setting_temp_path)
    merger = PdfFileMerger()
   
    file = open(str(setting_temp_path) + str(appointment_latter_doc.name) + '.pdf', 'wb')
   
    file.write(filecontent)
    merger.append(os.path.abspath(str(setting_temp_path) + str(appointment_latter_doc.name) + '.pdf'))
    file.close()

    return os.path.abspath(str(setting_temp_path) + str(appointment_latter_doc.name) + '.pdf')

@frappe.whitelist()
def email_esign_url(doc, url):
    print("......................................")
    appointment_latter_doc = frappe.get_doc("Appointment Letter", doc)
    reciever = appointment_latter_doc.custom_email_address
    print("...........................",reciever)
    subject = "Complete your E-Sign Process"

    msg = """"""
    msg += """<html><body>"""
    msg += """<span><b>Dear {0},</b></span><br><br>""".format(appointment_latter_doc.applicant_name)
    msg += """<span>Please Complete Yout E-sign Process</span><br>"""
    msg += """<span>Please Click Below URL</span><br>"""
    msg += """<span><a href="{0}"> Digio Link</a></span><br>""".format(url)	
    msg += """<span>Thank You.</span>"""
    msg += """</body></html>"""

    frappe.sendmail(recipients=reciever,
                    sender = 'anjukakran999@gmail.com',
                    subject= subject,
                    message= msg,
                    now=True)