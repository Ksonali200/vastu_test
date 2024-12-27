import frappe
from frappe.utils import today
from datetime import datetime, date




@frappe.whitelist()
def update_floating_leaves(doc):
    today = date.today()
    first_date_of_year = date(today.year, 1, 1)
    last_date_of_year = date(today.year, 12, 31)

    leave_doc = frappe.get_doc("Leave Type",doc)

    
    leave_doc.custom_floating_leaves = []
    
    floating_holidays = frappe.get_all("Floating Holidays",filters={'date': ["between",  (first_date_of_year, last_date_of_year)]}, fields=['*'])
    for i in floating_holidays:
        leave_doc.append("custom_floating_leaves",{
            'floating_leaves' : i.name,
            'date' : i.date,
        })
    leave_doc.save()

        # print(">>>>>>>",self.custom_floating_leaves)