# import frappe
# import json
# from frappe.core.doctype.comment.comment import Comment
# import re
# from frappe.utils import strip_html
# from frappe import _
# from bs4 import BeautifulSoup

# class CustomComment(Comment):
#     def validate(self):
#         if self.reference_doctype == "Employee" and self.content:
#             soup = BeautifulSoup(self.content, "html.parser")
#             plain_text = soup.get_text()
#             pattern = r"^[A-Za-z0-9@ ]*$"
#             if not re.match(pattern, plain_text):
#                 frappe.throw("Content contains invalid characters. Only alphanumeric characters, '@', and spaces are allowed.")
#             else:
#                 print("Content is valid.")



import re
import frappe


TARGET_DOCTYPES = [
    "Employee",
    "User",
    "Employee Pre Joining",
    "Leave Application",
    "Attendance Request",
    "Employee Resignation",
    "Employee Record Update",
    "Employee Transfer",
    "Employee Confirmation",
    "Employee Absconding",
    "Employee Onboarding",
    "Job Applicant",
    "Attendance"
]


@frappe.whitelist()
def validate_comment(doc, method):
    if doc.reference_doctype in TARGET_DOCTYPES and doc.comment_type == "Comment":
        if contains_disallowed_link(doc.content):
            frappe.throw("❌ Links are not allowed in the comments")

def contains_disallowed_link(text):
    urls = re.findall(r"https?://[^\s)<>]+|www\.[^\s)<>]+", text)

    allowed_patterns = [
        r"^https://vastu\.frappe\.cloud/app/user-profile/[^/\s]+$",
        r"^http://127\.0\.0\.1:8000/app/user-profile/[^/\s]+$"
    ]

    for url in urls:
        # Clean up trailing characters if any
        url = url.rstrip('.,)')
        if not any(re.match(pattern, url) for pattern in allowed_patterns):
            return True

    return False
