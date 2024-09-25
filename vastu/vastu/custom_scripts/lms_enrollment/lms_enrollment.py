import frappe
from frappe.utils import now, today

def on_update(doc, methods):
    if doc.progress and doc.progress == 100:
        doc.db_set("custom_end_date", now())