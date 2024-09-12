import frappe
from frappe.utils import now_datetime

@frappe.whitelist()
def delete_sent_and_error_email_queue():
    try:
        # Fetch records from Email Queue where status is 'Sent' or 'Error'
        email_queues = frappe.get_all('Email Queue', filters={
            'status': ['in', ['Sent', 'Error']]
        }, fields=['name'])
        
        # Delete each email queue record
        for email in email_queues:
            frappe.delete_doc('Email Queue', email['name'], force=True)
        
        # Commit changes to the database
        frappe.db.commit()

        # Log the successful deletion
        frappe.log(f"Deleted {len(email_queues)} email queue records at {now_datetime()}")

    except Exception as e:
        frappe.log_error(f"Failed to delete email queue records: {str(e)}", "Delete Email Queue")
        frappe.db.rollback()  # Rollback if there is an error

# def delete_email_queues():
#     # Checking the current weekday
#     # Get the current hour
#     current_hour = int(str(now_datetime())[11:13])
    
#     # Specify the trigger hour for deletion
#     trigger_hour = 14

#     # Check if today is Monday, Wednesday, or Friday and the current time is the trigger hour
#     if frappe.utils.get_datetime().weekday() in [0, 1, 2, 3, 4, 5, 6] and current_hour == trigger_hour:
#         # Get the names of Email Queues with status 'Sent' or 'Error'
#         deletable_email_queues = frappe.db.sql('''
#             SELECT
#                 name
#             FROM
#                 `tabEmail Queue`
#             WHERE
#                 status IN ('Sent', 'Error')
#         ''', as_dict=True)

#         # Convert the result to a list of names
#         deletable_email_queue_names = [queue['name'] for queue in deletable_email_queues]

#         if deletable_email_queue_names:
#             # Delete the email queues in safe update mode
#             frappe.db.sql('''
#                 DELETE FROM
#                     `tabEmail Queue`
#                 WHERE
#                     name IN %(deletable_email_queues)s
#             ''', values={'deletable_email_queues': deletable_email_queue_names})
#         else:
#             print("No email queues to delete")
