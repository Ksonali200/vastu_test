
import frappe


def validate(doc,method):
    fetch_entity_manager(doc.zone)

@frappe.whitelist()
def fetch_entity_manager(zone):
    zone_doc = frappe.get_doc('Zone', zone)
    return zone_doc

