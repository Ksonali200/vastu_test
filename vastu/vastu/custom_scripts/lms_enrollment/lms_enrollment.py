import frappe
from frappe.utils import now, today

def validate(doc, methods):
    pass
    # if doc.progress and doc.progress == 100:
    #     doc.db_set("custom_end_date", now())