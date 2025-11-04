import vastu.vastu.custom_scripts.appraisal_template.appraisal_template
#........
# import vastu.vastu.custom_scripts.holiday_list.holiday_list
# import vastu.vastu.custom_scripts.attendance_request.attendance_request

app_name = "vastu"
app_title = "Vastu"
app_publisher = "Indictarns"
app_description = "Vastu"
app_email = "indictrans@info.com"
app_license = "MIT"

# Includes in <head>

# ------------------

# website_route_rules = [
#     {"from_route": "/login", "to_route": "login"}
# ]


# include js, css files in header of desk.html
# app_include_css = "/assets/vastu/css/custom.css"

# app_include_js = "/assets/vastu/js/vastu.js"

app_include_js = ["/assets/vastu/js/employee_common.js",]

website_include_js = [
    "/assets/vastu/js/hide_forgot_password.js"
]

# include js, css files in header of web template
web_include_css = "/assets/vastu/css/hide_forgot_password.css"

# web_include_js = "/assets/vastu/js/web.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "vastu/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}



doctype_list_js = {
    "Attendance" : "vastu/custom_scripts/attendance/attendance_list.js",
    "Leave Application" : "vastu/custom_scripts/leave_application/leave_application_list.js",

    "Employee Transfer" : "vastu/custom_scripts/employee_transfer/employee_transfer_list.js",
    "Job Requisition" : "vastu/custom_scripts/job_requisition/job_requisition_list.js",
    # "Job Applicant":"vastu/custom_scripts/job_applicant/job_applicant_list.js",
    "Attendance Request":"vastu/custom_scripts/attendance_request/attendance_request_list.js",
    "Appraisal":"vastu/custom_scripts/appraisal/appraisal_list.js",
    "User":"vastu/custom_scripts/user/user.js",
    

}




# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
#   "Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
#   "methods": "vastu.utils.jinja_methods",
#   "filters": "vastu.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "vastu.install.before_install"
# after_install = "vastu.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "vastu.uninstall.before_uninstall"
# after_uninstall = "vastu.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "vastu.utils.before_app_install"
# after_app_install = "vastu.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "vastu.utils.before_app_uninstall"
# after_app_uninstall = "vastu.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "vastu.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

permission_query_conditions = {
    # "Job Applicant": "vastu.vastu.custom_scripts.job_applicant.job_applicant.get_permission_query_conditions",
    # "LMS Enrollment":"vastu.vastu.custom_scripts.lms_enrollment.lms_enrollment.get_permission_query_conditions",
    # "LMS Certificate":"vastu.vastu.custom_scripts.lms_certificate.lms_certificate.get_permission_query_conditions"
}
#
# has_permission = {
#   "Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

override_doctype_class = {
    "Employee Checkin": "vastu.vastu.custom_scripts.employee_checkin.employee_checkin.CustomEmployeeCheckin",

    "Employee Transfer": "vastu.vastu.custom_scripts.employee_transfer.employee_transfer.CustomEmployeeTransfer",
    "Job Requisition": "vastu.vastu.custom_scripts.job_requisition.job_requisition.JobRequisition",
    "Employee": "vastu.vastu.custom_scripts.employee.employee.CustomEmployee",
    "Leave Application": "vastu.vastu.custom_scripts.leave_application.leave_application.CustomLeaveApplication",
    "Shift Type" : "vastu.vastu.custom_scripts.shift_type.shift_type.CustomShiftType",
    "Attendance Request": "vastu.vastu.custom_scripts.attendance_request.attendance_request.CustomAttendanceRequest",
    "Leave Policy Assignment": "vastu.vastu.custom_scripts.leave_policy_assignment.leave_policy_assignment.CustomLeavePolicyAssignment",
   
    #..........
    # "Comment": "vastu.vastu.custom_scripts.comment.comment.CustomComment",
    "Appraisal Cycle": "vastu.vastu.custom_scripts.appraisal_cycle.appraisal_cycle.CustomAppraisalCycle",
    "Appraisal" : "vastu.vastu.custom_scripts.appraisal.appraisal.CustomAppraisal",
    "Employee Performance Feedback": "vastu.vastu.custom_scripts.employee_performance_feedback.employee_performance_feedback.CustomEmployeePerformanceFeedback",
    "Leave Allocation": "vastu.vastu.custom_scripts.leave_allocation.leave_allocation.CustomLeaveAllocation",
}   #............


     

# Document Events
# ---------------
# Hook on document methods and events


# Scheduled Tasks
# ---------------

scheduler_events = {
#   "all": [
#       "vastu.tasks.all"
#   ],
#   "daily": [
#       "vastu.tasks.daily"
#   ],
    # "hourly": [
    # ],
#   "weekly": [
#       "vastu.tasks.weekly"
#   ],
#   "monthly": [
#       "vastu.tasks.monthly"
#   ],
}

# Testing
# -------

# before_tests = "vastu.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
#   "frappe.desk.doctype.event.event.get_events": "vastu.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
#   "Task": "vastu.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["vastu.utils.before_request"]
# after_request = ["vastu.utils.after_request"]

# Job Events
# ----------
# before_job = ["vastu.utils.before_job"]
# after_job = ["vastu.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
#   {
#       "doctype": "{doctype_1}",
#       "filter_by": "{filter_by}",
#       "redact_fields": ["{field_1}", "{field_2}"],
#       "partial": 1,
#   },
#   {
#       "doctype": "{doctype_2}",
#       "filter_by": "{filter_by}",
#       "partial": 1,
#   },
#   {
#       "doctype": "{doctype_3}",
#       "strict": False,
#   },
#   {
#       "doctype": "{doctype_4}"
#   }
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
#   "vastu.auth.validate"
# ]

# after_migrate = "vastu.vastu.scheduler.create_leave_policy_assignment_for_confirmed"




# after_migrate = [   
#                     "vastu.vastu.scheduler.enqueue_leave_allocation_for_onprobation_employee_everymonth",
#                     "vastu.vastu.scheduler.expired_passed_leave_allocation",
#                 ]







doc_events = {
    "Employee": {
        # "on_update" :["vastu.vastu.custom_scripts.employee.employee.on_update"],
        "before_validate" :["vastu.vastu.custom_scripts.employee.employee.before_validate"],
        # "before_save" :["vastu.vastu.custom_scripts.employee.employee.before_save"],
        # "before_save" :["vastu.vastu.custom_scripts.employee.employee.after_insert_emp"],
        "after_insert" :[
            "vastu.vastu.custom_scripts.employee.employee.on_after_insert", 
            "vastu.vastu.custom_scripts.employee.employee.after_insert_emp",
            "vastu.api.assign_role_profile_to_user"
            ],
        },

    "Job Offer": {
        "before_submit" :["vastu.vastu.custom_scripts.job_offer.job_offer.before_submit"],
        "on_update_after_submit" :["vastu.vastu.custom_scripts.job_offer.job_offer.on_update_after_submit"],
        "after_insert": ["vastu.vastu.custom_scripts.job_offer.job_offer.after_insert"],
        # "autoname": ["vastu.vastu.custom_scripts.job_offer.job_offer.autoname"],
        "validate": ["vastu.vastu.custom_scripts.job_offer.job_offer.validate"],
    },

    "Employee Separation": {
        "on_submit" :["vastu.vastu.custom_scripts.employee_separation.employee_separation.on_submit"],
        # "on_update_after_submit" :["vastu.vastu.custom_scripts.employee_separation.employee_separation.on_update_after_submit"],
    },

    "Employee Onboarding": {
        "validate" :["vastu.vastu.custom_scripts.employee_onboarding.employee_onboarding.validate"],
    },

     "Exit Interview": {
        "on_submit" :["vastu.vastu.custom_scripts.exit_interview.exit_interview.on_submit"],
    },
    
     "Branch": {
        "validate" :["vastu.vastu.custom_scripts.branch.branch.validate"],
    },
    
     "Job Requisition": {
        "validate" :["vastu.vastu.custom_scripts.job_requisition.job_requisition.validate"],
    },

     "Travel Request": {
        "on_submit" :["vastu.vastu.custom_scripts.travel_request.travel_request.on_submit"],
    },
     "Job Opening": {
        "validate" :["vastu.vastu.custom_scripts.job_opening.job_opening.validate"],
    },
    "Job Applicant": {
        "validate" :["vastu.vastu.custom_scripts.job_applicant.job_applicant.validate"],
    },
    "Course Lesson": {
        "validate" :["vastu.vastu.custom_scripts.course_lesson.course_lesson.validate_lesson_courese"],
        "on_update" :["vastu.vastu.custom_scripts.course_lesson.course_lesson.on_update_lc"],
    },
    "LMS Enrollment": {
        "validate" :["vastu.vastu.custom_scripts.lms_enrollment.lms_enrollment.validate"],
        "after_insert": ["vastu.vastu.custom_scripts.lms_enrollment.lms_enrollment.after_insert"],
    },

    "LMS Quiz Submission": {
        "validate" :["vastu.vastu.custom_scripts.lms_quiz_submission.lms_quiz_submission.validate"],
        "after_insert" :["vastu.vastu.custom_scripts.lms_quiz_submission.lms_quiz_submission.after_insert"],
    },

     "LMS Course Progress": {
        "after_insert" :["vastu.vastu.custom_scripts.lms_course_progress.lms_course_progress.after_insert"],
    },

    "Employee Transfer": {
        "validate" :["vastu.vastu.custom_scripts.employee_transfer.employee_transfer.validate"],
        "on_update" :["vastu.vastu.custom_scripts.employee_transfer.employee_transfer.on_update"],
        "autoname": ["vastu.vastu.custom_scripts.employee_transfer.employee_transfer.autoname"]
    },
    
    "Attendance Request": {
        "validate" :["vastu.vastu.custom_scripts.attendance_request.attendance_request.validate"],
    },

    # ...........
    "Appraisal Template": {
        "validate" :["vastu.vastu.custom_scripts.appraisal_template.appraisal_template.validate"],
    },
    # .........

    # "Leave Type": {
    #     "autoname" :["vastu.vastu.custom_scripts.leave_type.leave_type.autoname"],
    # },

    "Attendance": {
        "validate" :["vastu.vastu.custom_scripts.attendance.attendance.validate"],
    },

    "Appointment Letter": {
        "autoname" :["vastu.vastu.custom_scripts.appointment_latter.appointment_latter.autoname"],
    },

    "Leave Application": {
        "validate" :[
            "vastu.vastu.custom_scripts.leave_application.leave_application.validate",
            "vastu.vastu.custom_scripts.leave_application.leave_application.validate_special_leaves",
            "vastu.vastu.custom_scripts.leave_application.leave_application.bereavement_leave_validate",
            ],
        "after_insert" :["vastu.vastu.custom_scripts.leave_application.leave_application.after_insert"],
    },

    "LMS Certificate": {
        "after_insert" :["vastu.vastu.custom_scripts.lms_certificate.lms_certificate.after_insert"],
    },

    "Task": {
        "on_update" :"vastu.vastu.custom_scripts.task.task.validate_status"
    },
    
    "Employee Checkin":{
        "after_insert":"vastu.vastu.custom_scripts.employee_checkin.employee_checkin.after_insert"
    },
    "Comment": {
        "validate": "vastu.vastu.custom_scripts.comment.comment.validate_comment"
    },
}


# include js in doctype views
doctype_js = {
    "Designation" : "vastu/custom_scripts/designation/designation.js",
    "Employee Checkin" : "vastu/custom_scripts/employee_checkin/employee_checkin.js",
    "Employee" : "vastu/custom_scripts/employee/employee.js",
    "Employee Onboarding" : "vastu/custom_scripts/employee_onboarding/employee_onboarding.js",
    "Employee Separation" : "vastu/custom_scripts/employee_separation/employee_separation.js",
    "Exit Interview" : "vastu/custom_scripts/exit_interview/exit_interview.js",
    "Job Offer":"vastu/custom_scripts/job_offer/job_offer.js",
    "Branch" : "vastu/custom_scripts/branch/branch.js",
    "Shift Type" : "vastu/custom_scripts/shift_type/shift_type.js",
    "Job Requisition" : "vastu/custom_scripts/job_requisition/job_requisition.js",
    "Job Applicant":"vastu/custom_scripts/job_applicant/job_applicant.js",
    "Employee Transfer":"vastu/custom_scripts/employee_transfer/employee_transfer.js",
    "Appointment Letter" : "vastu/custom_scripts/appointment_latter/appointment_latter.js",
    "LMS Enrollment" : "vastu/custom_scripts/lms_enrollment/lms_enrollment.js",

    "Attendance Request": "vastu/custom_scripts/attendance_request/attendance_request.js",
    #.................
    "Appraisal Template" : "vastu/custom_scripts/appraisal_template/appraisal_template.js",
    "Appraisal" : "vastu/custom_scripts/appraisal/appraisal.js",
    #.................
    "Appraisal Cycle" : "vastu/custom_scripts/appraisal_cycle/appraisal_cycle.js",
    #.................


    "Leave Type" : "vastu/custom_scripts/leave_type/leave_type.js",
    "Leave Application" : "vastu/custom_scripts/leave_application/leave_application.js",
    "Employee Resignation": "vastu/doctype/employee_resignation/employee_resignation_list.js",
    "Attendance": "vastu/custom_scripts/attendance/attendance.js",
}




fixtures = [
    # {"dt":"Workflow State"},
    # {"dt":"Workflow Action Master"},
    # {"dt":"Workflow"},
    {"dt": "Print Format", "filters": {"module": "Vastu"}},
    
#   {"dt":"Role", 
#       "filters":
#           {"name":
#                 ["in",
#                     [
#                       'HR Head',
#                       'L1 Manager',
#                       'L2 Manager',
#                         'Exit Function Manager',
#                       'Employee Pre Joining',
#                         'Applicant',
#                         'Pre joining approver',
#                         'Data Import'
                    
#                     ],
#                 ]
#             }
#     },

#    {"dt":"Module Profile", 
#       "filters":
#           {"name":
#                 ["in",
#                     [
#                       'Pre Joining'
#                     ],
#                 ]
#             }
#     },


#     {"dt":"Report","filters":
#         {"module": "Vastu"}
#     },
     

    # {"dt": "Property Setter", "filters": {"module": "Vastu"}},

    
#     {"dt":"Workspace","filters":
#         {"name": ["in", ["Pre Joining","Employee Lifecycle"]]}
#     },
    # {"dt":"Custom DocPerm","filters":
    #     {"name": ["in",
    #               [
    #                   '1653aa1d08',
    #                   '053d7a33f7',
    #                   '564fe981db',
    #                   'c4a1363cdb',
    #                   '3bbb5b27c2',
    #               ]

    #     ]}
    # },

]

override_doctype_dashboards = {
    "Employee": "vastu.vastu.custom_scripts.employee.employee_dashboard.get_dashboard_for_employee",
}


# Scheduled Tasks
# ---------------

scheduler_events = {                               
    "cron": {
        "0 15 * * *":["vastu.vastu.scheduler.calculate_age_of_employee"],
        "0 19 * * *":["vastu.vastu.scheduler.scheduler_for_normal_shift"],
        "1 0 * * *": ["vastu.vastu.scheduler.allocate_maternity_leave","vastu.vastu.scheduler.allocate_paternity_leave"],
        "0 0 1 * *":["vastu.vastu.scheduler.allocate_wellness_leaves"],
        # "0 0 2 * *":["vastu.vastu.scheduler.allocate_wellness_leaves"],
        "10 18 * * *":["vastu.vastu.scheduler.generate_backdated_attendance_in_batches"],
        "0 6 * * *":["vastu.vastu.scheduler.employee_confirmation_daily_reminder"],
        "0 0 * * *":["vastu.vastu.scheduler.update_holidaylist"],
        "0 23 * * *":["vastu.vastu.scheduler.update_branch_user_permission"],
        "0 22 * * *":["vastu.vastu.scheduler.update_employee_status"],
        "0 2 * * *":["vastu.vastu.scheduler.update_employee_user_permission"],
        "0 1 * * *":["vastu.vastu.scheduler.delete_previous_user_permission"],
        "0 4 * * *":["vastu.vastu.scheduler.update_resignation_docstatus"],
        "0 5 * * *":["vastu.vastu.scheduler.resignation_user_disable_for_passed_dated"],
        "30 20 * * *":["vastu.vastu.scheduler.create_attendance_for_leave_application"],
        # "30 21 * * *":["vastu.vastu.scheduler.create_attendance_for_attendance_request"],
        "*/30 * * * *":["vastu.vastu.scheduler.update_enrollment"],
        "*/15 * * * *":["vastu.vastu.scheduler.update_enrollment_from_quizsubmission"],
        "30 23 * * *":["vastu.vastu.scheduler.leave_allocation_for_floating_leave_joiningdate"],
        "0 3 1 * *":["vastu.vastu.scheduler.leave_allocation_for_onprobation_employee_everymonth"],

        #..................................for Temporery script...........................
        # "0 3 1 * *":["vastu.vastu.scheduler.create_leave_policy_assignment"],
        # "0 0 1 1 *":["vastu.vastu.scheduler.update_confimation_date"],

        "0 0 1 2 *":["vastu.vastu.scheduler.set_user_permission_for_state"],
        "0 0 1 3 *":["vastu.vastu.scheduler.set_hr_manager_from_state"],
        "0 0 1 4 *":["vastu.vastu.scheduler.set_hr_manager_in_state"],
        "0 0 1 1 *":["vastu.vastu.scheduler.set_leave_allocation"],
        "0 0 2 * *":["vastu.vastu.scheduler.update_inactive_emp"],
        # "*/30 * * 1 *":["vastu.vastu.scheduler.set_user_permission_for_entity_manager"],
        "0 10 * * *": ["vastu.vastu.scheduler.custom_birthday_wishes"],
        "30 9 * * *": ["vastu.vastu.scheduler.custom_anniversary_wishes"],
        "30 7 * * *": ["vastu.vastu.custom_scripts.leave_application.leave_application.check_and_apply_sandwich_leave_enque"],

        #update company in employeec checkin
        "*/2 * * * *":["vastu.vastu.scheduler.update_company_in_employee_checkin"],
        "*/1 * * * *":["vastu.vastu.scheduler.update_company_in_employee_record"],
        # "*/3 * * * *":["vastu.vastu.scheduler.delete_employee_checkin"],
        # "*/4 * * * *":["vastu.vastu.scheduler.delete_employee"],


        #temp psp state change one time activity
        # "*/4 * * * *":["vastu.vastu.scheduler.update_pip_state"],
        # "*/3 * * * *":["vastu.vastu.scheduler.restore_employee_checkins"],

        # "20 11 30 10 *": ["vastu.vastu.scheduler.sheculer_to_allocate_leave_who_dont_have_leave_alllocation_enque"],
        # "15 8 1 * *": ["vastu.vastu.scheduler.monthly_leave_allocation_enque"],
    },

    "daily": [
        "vastu.vastu.custom_scripts.email_queue.email_queue.delete_sent_and_error_email_queue"
    ],

}

override_whitelisted_methods = {
    "hrms.hr.doctype.employee_onboarding.employee_onboarding.make_employee": "vastu.vastu.custom_scripts.employee_onboarding.employee_onboarding.make_employee",
    "hrms.hr.doctype.leave_application.leave_application.get_holidays": "vastu.vastu.custom_scripts.leave_application.leave_application.get_holidays",
    "hrms.hr.doctype.leave_application.leave_application.get_number_of_leave_days": "vastu.vastu.custom_scripts.leave_application.leave_application.get_number_of_leave_days",

    "lms.lms.api.save_current_lesson" : "vastu.api.save_current_lesson",
    "lms.lms.doctype.course_lesson.course_lesson.save_progress" : "vastu.api.save_progress",
    "lms.lms.doctype.lms_certificate.lms_certificate.create_certificate" : "vastu.vastu.custom_scripts.lms_certificate.lms_certificate.create_certificate",
    "vastu.api.mybiz_employee_list": "vastu.api.mybiz_employee_list",
}




