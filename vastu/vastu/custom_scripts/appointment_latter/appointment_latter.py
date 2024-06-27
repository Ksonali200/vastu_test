import frappe
from hrms.hr.doctype.appointment_letter.appointment_letter import AppointmentLetter
from frappe.utils.pdf import get_pdf, cleanup
import requests
import json
import base64
import os
from PyPDF2 import PdfFileMerger

digio_setting = frappe.get_single("Digio Setting")

@frappe.whitelist()
def esign_process(doc):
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
        # NEED TO CREATE NEW DOC FOR ESIGN
        return 1
    except requests.HTTPError as e:
        print(e)
        return 0
    except Exception as e:
        print(e)
        return 0



def prepare_mr_esign(appointment_latter_doc):
    html = frappe.get_print("Appointment Letter", appointment_latter_doc.name, 'Appointment Letter', doc=appointment_latter_doc, no_letterhead = True)
    frappe.local.response.filename = "{name}.pdf".format(
        name=appointment_latter_doc.name.replace(" ", "-").replace("/", "-")
    )
    filecontent = get_pdf(html)
    print(filecontent)
    setting_temp_path = digio_setting.file_path
   
    merger = PdfFileMerger()
   
    file = open(str(setting_temp_path) + str(appointment_latter_doc.name) + '.pdf', 'wb')
   
    file.write(filecontent)
    merger.append(os.path.abspath(str(setting_temp_path) + str(appointment_latter_doc.name) + '.pdf'))
    file.close()

    return os.path.abspath(str(setting_temp_path) + str(appointment_latter_doc.name) + '.pdf')