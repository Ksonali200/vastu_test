
import frappe


def validate(doc,method):
    fetch_entity_manager(doc.city)

@frappe.whitelist()
def fetch_entity_manager(city):
    city_doc = frappe.get_doc('City', city)
    return city_doc