# import frappe
# from frappe.utils import now, today

# def on_update(doc, methods):
#     print("1111111111111111")
#     print(".................",type(doc.progress))
#     if doc.progress and doc.progress == 100:
#         print("22222222222222222")
#         doc.db_set("custom_end_date", now())
#         frappe.db.commit()