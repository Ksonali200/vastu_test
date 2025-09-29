# # import frappe

# # def execute(filters=None):
# #     filters = filters or {}

# #     columns = [
# #         "Company Email:Data:180",
# #         "Company:Data:150",
# #         "Emp ID:Data:120",
# #         "Employee Name:Data:150",
# #         "Personal Email:Data:180",
# #         "Date of Joining:Date:100",
# #         "Status:Data:100",
# #         "Designation:Data:150",
# #         "Function:Data:120",
# #         "State Bifurcation:Data:150",
# #         "Zone:Data:100",
# #         "Branch:Data:120",
# #         "State:Data:120",
# #     ]

# #     data = []

# #     course_filters = {}
# #     if filters.get("courses"):
# #         course_filters["name"] = ["in", filters.get("courses")]
# #     if filters.get("upcoming"):
# #         course_filters["upcoming"] = 1
# #     if filters.get("published"):
# #         course_filters["published"] = 1
# #     if filters.get("custom_enrollment"):
# #         course_filters["custom_enrollment"] = 1

# #     courses = frappe.get_all("LMS Course", filters=course_filters, fields=["name"])
# #     course_list = [c.name for c in courses]

# #     for course in course_list:
# #         columns.append(f"{course}:Percent:100")

# #     employee_filters = {}
# #     if filters.get("status"):
# #         employee_filters["status"] = filters.get("status")

# #     employees = frappe.get_all(
# #         "Employee",
# #         filters=employee_filters,
# #         fields=[
# #             "company_email",
# #             "company",
# #             "name",
# #             "employee_name",
# #             "personal_email",
# #             "date_of_joining",
# #             "status",
# #             "designation",
# #             "department",
# #             "state_bifurcation",
# #             "zone",
# #             "branch",
# #             "state",
# #             "user_id"
# #         ]
# #     )

# #     user_ids = [emp.user_id for emp in employees if emp.user_id]

# #     enrollments = frappe.get_all(
# #         "LMS Enrollment",
# #         filters={"member": ["in", user_ids]},
# #         fields=["member", "course", "progress","custom_start_date","custom_end_date"]
# #     )

# #     enrollment_map = {(e.member, e.course): e.progress for e in enrollments}

# #     for emp in employees:
# #         row = [
# #             emp.company_email or "",
# #             emp.company or "",
# #             emp.name or "",
# #             emp.employee_name or "",
# #             emp.personal_email or "",
# #             emp.date_of_joining or "",
# #             emp.status or "",
# #             emp.designation or "",
# #             emp.department or "",
# #             emp.state_bifurcation or "",
# #             emp.zone or "",
# #             emp.branch or "",
# #             emp.state or ""
# #         ]

# #         for course in course_list:
# #             progress = enrollment_map.get((emp.user_id, course), 0)
# #             row.append(progress)

# #         data.append(row)

# #     return columns, data

# import frappe
# from datetime import datetime

# def execute(filters=None):
#     filters = filters or {}

#     # Base columns
#     columns = [
#         "Company Email:Data:180",
#         "Company:Data:150",
#         "Emp ID:Data:120",
#         "Employee Name:Data:150",
#         "Personal Email:Data:180",
#         "Date of Joining:Date:100",
#         "Status:Data:100",
#         "Designation:Data:150",
#         "Function:Data:120",
#         "State Bifurcation:Data:150",
#         "Zone:Data:100",
#         "Branch:Data:120",
#         "State:Data:120",
#     ]

#     data = []

#     # Course filters
#     course_filters = {}
#     if filters.get("courses"):
#         course_filters["name"] = ["in", filters.get("courses")]
#     if filters.get("upcoming"):
#         course_filters["upcoming"] = 1
#     if filters.get("published"):
#         course_filters["published"] = 1
#     if filters.get("custom_enrollment"):
#         course_filters["custom_enrollment"] = 1

#     # Fetch courses with name and title
#     courses = frappe.get_all(
#         "LMS Course",
#         filters=course_filters,
#         fields=["name", "title"]
#     )

#     # Use course title for columns
#     course_titles = {c.name: c.title for c in courses}

#     # Add columns for each course: Progress and Days
#     for course_name, title in course_titles.items():
#         columns.append(f"{title}-Progress:Percent:100")
#         columns.append(f"{title}-Days:Int:120")

#     # Employee filters
#     employee_filters = {}
#     if filters.get("status"):
#         employee_filters["status"] = filters.get("status")

#     employees = frappe.get_all(
#         "Employee",
#         filters=employee_filters,
#         fields=[
#             "company_email",
#             "company",
#             "name",
#             "employee_name",
#             "personal_email",
#             "date_of_joining",
#             "status",
#             "designation",
#             "department",
#             "state_bifurcation",
#             "zone",
#             "branch",
#             "state",
#             "user_id"
#         ]
#     )

#     user_ids = [emp.user_id for emp in employees if emp.user_id]

#     # Get enrollments with progress and start/end dates
#     enrollments = frappe.get_all(
#         "LMS Enrollment",
#         filters={"member": ["in", user_ids]},
#         fields=["member", "course", "progress", "custom_start_date", "custom_end_date"]
#     )

#     # Map enrollments for easy lookup
#     enrollment_map = {
#         (e.member, e.course): {
#             "progress": e.progress,
#             "start_date": e.custom_start_date,
#             "end_date": e.custom_end_date
#         }
#         for e in enrollments
#     }

#     # Prepare data rows
#     for emp in employees:
#         row = [
#             emp.company_email or "",
#             emp.company or "",
#             emp.name or "",
#             emp.employee_name or "",
#             emp.personal_email or "",
#             emp.date_of_joining or "",
#             emp.status or "",
#             emp.designation or "",
#             emp.department or "",
#             emp.state_bifurcation or "",
#             emp.zone or "",
#             emp.branch or "",
#             emp.state or ""
#         ]

#         for course_name in course_titles:
#             enrollment = enrollment_map.get((emp.user_id, course_name), {})

#             # Progress
#             progress = enrollment.get("progress", 0)
#             row.append(progress)

#             # Days difference
#             start_date = enrollment.get("start_date")
#             end_date = enrollment.get("end_date")
#             if start_date and end_date:
#                 if isinstance(start_date, str):
#                     start_date = datetime.strptime(start_date, "%Y-%m-%d")
#                 if isinstance(end_date, str):
#                     end_date = datetime.strptime(end_date, "%Y-%m-%d")
#                 days_diff = (end_date - start_date).days
#             else:
#                 days_diff = 0
#             row.append(days_diff)

#         data.append(row)

#     return columns, data


