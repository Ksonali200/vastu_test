import frappe
from frappe.model.naming import make_autoname

def validate(doc,method):
    print("..........................",doc.custom_date)
    if not doc.job_code:
        prefix = "JD.#####"
        x = make_autoname(prefix)
        doc.job_code = x



    # branch_doc = frappe.get_doc("Branch" , doc.location)
    # for i in branch_doc.custom_entity_manager:
    #     doc.custom_zonal_branch_manager = i.manager
    #     doc.custom_zonal_branch_manager_name = i.manager_name
    #     doc.custom_zonal_branch_manager_id = i.company_email

    
    