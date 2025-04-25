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


