import frappe
from frappe import _



# def after_install():
# 	set_user_permissions()
	
    
def set_user_permissions():
	x = frappe.get_single("Vastu Settings")
	x.exeute_upload_process()

