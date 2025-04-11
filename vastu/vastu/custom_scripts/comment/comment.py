import frappe
import json
from frappe.core.doctype.comment.comment import Comment
import re
from frappe.utils import strip_html
from frappe import _