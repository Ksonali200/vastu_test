import frappe
import json
from frappe.core.doctype.comment.comment import Comment
import re
from frappe.utils import strip_html
from frappe import _

COMMENT_PATTERN = re.compile(r"([a-zA-Z\s]+)$")
class CustomComment(Comment):

    def validate(self):
        if not self.comment_email:
            self.comment_email = frappe.session.user
        self.content = frappe.utils.sanitize_html(self.content, always_sanitize=True)
        plain_text = strip_html(self.content)

        if self.reference_doctype == 'Employee':
            plain_text = plain_text.strip()
            match = COMMENT_PATTERN.match(plain_text)
            throw = True
            if not match and throw:
                frappe.throw(
                    frappe._("{0} Special Character is not Accept").format(plain_text), frappe.InvalidPhoneNumberError
            )
        