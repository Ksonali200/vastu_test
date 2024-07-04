import frappe
import uuid
from frappe.utils.file_manager import save_file, save_file_on_filesystem
import requests

no_cache = 1
@frappe.whitelist(allow_guest=True)
def get_context(context):
    print(frappe.form_dict['docid'])
    digio_setting = frappe.get_single("Digio Setting")
    if digio_setting.select_mode == "Sendbox":
        URL = "https://ext.digio.in:444/v2/client/document/download?document_id=%s" %(frappe.form_dict['docid'])
        TOKEN = digio_setting.snadbox_token
    if digio_setting.select_mode == "Production":
        URL =  "https://api.digio.in/v2/client/document/download?document_id=%s" %(frappe.form_dict['docid'])
        TOKEN = digio_setting.production_token


    payload = {}
    headers = {
        'authorization': str(TOKEN)
    }
    response = requests.request("GET", URL, headers=headers, data=payload)
    print(response)
 
    esign_doc = frappe.get_all("E sign Request", filters={"digio_doc_id": frappe.form_dict['docid']})
    print(esign_doc)
    if esign_doc:
        eDoc = frappe.get_doc("E sign Request", esign_doc[0].name)
        fil = save_file(fname=frappe.form_dict['docid']+".pdf", content=response.content, dt="E sign Request", dn=eDoc.name,
                            folder=None, decode=True, is_private=0, df='attechment')
        print(fil)

	
@frappe.whitelist(allow_guest=True)
def get_esign_success_data(docid, status, digio_doc_id, message):
    print(frappe.form_dict['docid'])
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
    print(response)
 
    esign_doc = frappe.get_all("E sign Request", filters={"digio_doc_id": docid})
    print(esign_doc)
    if esign_doc:
        eDoc = frappe.get_doc("E sign Request", esign_doc[0].name)
        fil = save_file(fname=docid+".pdf", content=response.content, dt="E sign Request", dn=eDoc.name,
                            folder=None, decode=True, is_private=0, df='attechment')
        print(fil)