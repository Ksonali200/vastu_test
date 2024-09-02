import frappe

def validate(doc, methods):
    if doc.passing_percentage <= doc.percentage:
        doc.db_set("custom_result", "Pass")
    else:
        doc.db_set("custom_result", "Fail")