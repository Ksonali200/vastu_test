import frappe
from frappe.model.document import Document
import monk
 


def new_raise_no_permission_to(self, perm_type):
    print(self.doctype,".........self........llll...........")
    """Raise `frappe.PermissionError`."""
    frappe.flags.error_message = (
        _("Insufficient Permission for {0}").format(self.doctype) + f" ({frappe.bold(_(perm_type))})"
    )
    raise frappe.PermissionError

monk.Document.raise_no_permission_to = new_raise_no_permission_to
obj = monk.Document() 
obj.raise_no_permission_to()
