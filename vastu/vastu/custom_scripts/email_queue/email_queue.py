import frappe
from frappe.utils import now_datetime, time_diff_in_hours,pretty_date, now, add_to_date
from datetime import datetime, date
from email.utils import formataddr

def delete_email_queues():
    # Checking the current weekday
    # Get the current hour
    current_hour = int(str(now_datetime())[11:13])
    
    # Specify the trigger hour for deletion
    trigger_hour = 11

    # Check if today is Monday, Wednesday, or Friday and the current time is the trigger hour
    if frappe.utils.get_datetime().weekday() in [0, 1, 2, 3, 4, 5, 6] and current_hour == trigger_hour:
        # Get the names of Email Queues with status 'Sent' or 'Error'
        deletable_email_queues = frappe.db.sql('''
            SELECT
                name
            FROM
                `tabEmail Queue`
            WHERE
                status IN ('Sent', 'Error')
        ''', as_dict=True)

        # Convert the result to a list of names
        deletable_email_queue_names = [queue['name'] for queue in deletable_email_queues]

        if deletable_email_queue_names:
            # Delete the email queues in safe update mode
            frappe.db.sql('''
                DELETE FROM
                    `tabEmail Queue`
                WHERE
                    name IN %(deletable_email_queues)s
            ''', values={'deletable_email_queues': deletable_email_queue_names})
        else:
            print("No email queues to delete")
