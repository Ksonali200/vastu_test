import frappe


def on_submit(doc,method):
    # pass
    # print("...................Submit")
    
    emp_doc=frappe.get_doc("Employee" , doc.employee)
    
    doj = emp_doc.date_of_joining
    # print("........emp_doc...........",emp_doc)
    emp_doc.db_set('entity_date_of_joining',doc.transfer_date)
    emp_doc.db_set('date_of_joining',doj)
    # frappe.db.commit()
    # # emp_doc.entity_date_of_joining = doc.transfer_date
    # print(".................date.......",emp_doc.entity_date_of_joining)
    # # emp_doc.save()