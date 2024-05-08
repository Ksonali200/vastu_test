import frappe

def validate(doc,method):
    branch_doc = frappe.get_doc("Branch" , doc.location)
    print(branch_doc)
    for i in branch_doc.custom_entity_manager:
        doc.custom_zonal_branch_manager = i.manager
        doc.custom_zonal_branch_manager_name = i.manager_name
        doc.custom_zonal_branch_manager_id = i.company_email

    
    