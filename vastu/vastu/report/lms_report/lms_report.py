# Copyright (c) 2024, Indictarns and contributors
# For license information, please see license.txt

import frappe

from bs4 import BeautifulSoup


def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	columns =  [
		{
			"fieldname": "emp_code",
			"label": "Employee Code",
			"fieldtype": "Link",
			"options": "Employee",
			"width": 100,
		},
		{
			"fieldname": "emp_name",
			"label": "Employee Name",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "status",
			"label": "Status",
			"fieldtype": "Data",
			"width": 90,
		},
		{
			"fieldname": "business_vertical",
			"label": "Business Vertical",
			"options": "Business Vertical",
			"fieldtype": "Link",
			"width": 140,
		},
		{
			"fieldname": "department",
			"label": "Department",
			"options": "Department",
			"fieldtype": "Link",
			"width": 100,
		},
		{
			"fieldname": "date_of_joining",
			"label": "Date of Joining",
			"fieldtype": "Date",
			"width": 120,
		},
		{
			"fieldname": "zone",
			"label": "Zone",
			"fieldtype": "Data",
			"width": 70,
		},
		{
			"fieldname": "state",
			"label": "State",
			"fieldtype": "Data",
			"width": 130,
		},
		{
			"fieldname": "state_bifurcation",
			"label": "State Bifurcation",
			"options": "State Bifurcation",
			"fieldtype": "Link",
			"width": 140,
		},
		{
			"fieldname": "branch",
			"label": "Branch",
			"options": "Branch",
			"fieldtype": "Link",
			"width": 90,
		},
		{
			"fieldname": "company_email",
			"label": "Company Email",
			"fieldtype": "Data",
			"width": 140,
		},
		{
			"fieldname": "designation",
			"label": "Designation",
			"options": "Designation",
			"fieldtype": "Link",
			"width": 150,
		},
		{
			"fieldname": "l1_manager",
			"label": "L1 Manager",
			"options": "User",
			"fieldtype": "Link",
			"width": 150,
		},
		{
			"fieldname": "l2_manager",
			"label": "L2 Manager",
			"options": "User",
			"fieldtype": "Link",
			"width": 150,
		},
		{
			"fieldname": "hr_manager",
			"label": "HR Manager",
			"options": "User",
			"fieldtype": "Link",
			"width": 150,
		},
		{
			"fieldname": "course",
			"label": "Course",
			"options": "LMS Course",
			"fieldtype": "Link",
			"width": 150,
		},
		{
			"fieldname": "custom_start_date",
			"label": "Enrolled on",
			"fieldtype": "Datetime",
			"width": 160,
		},
		{
			"fieldname": "custom_assigned_by",
			"label": "Assigned By",
			"fieldtype": "Data",
			"width": 120,
		},
		{
			"fieldname": "custom_end_date",
			"label": "Completion date",
			"fieldtype": "Datetime",
			"width": 160,
		},
		{
			"fieldname": "progress",
			"label": "Progress %",
			"fieldtype": "Data",
			"width": 100,
		},
		{
			"fieldname": "percentage",
			"label": "Score in %",
			"fieldtype": "Data",
			"width": 100,
		},
		{
			"fieldname": "result",
			"label": "Result",
			"fieldtype": "Data",
			"width": 100,
		},
		# {
		# 	"fieldname": "certificate",
		# 	"label": "LMS Certificate",
		# 	"fieldtype": "Data",
		# 	"width": 130,
		# },
		{
			"fieldname": "question",
			"label": "Question",
			"fieldtype": "Data",
			"width": 400,
		},
		{
			"fieldname": "answer",
			"label": "Answer",
			"fieldtype": "Data",
			"width": 400,
		},
		
		
	]
	
	return columns
def get_data(filters):
	conditions = ""
	course_filter = filters.get("course")

	if course_filter:
		if isinstance(course_filter, list):
			courses = "', '".join(course_filter)
			conditions += " AND tle.course IN ('{0}')".format(courses)
		else:
			conditions += " AND tle.course = '{0}'".format(course_filter)

	query = f"""
		SELECT 
			te.name  as emp_code,
			te.employee_name as emp_name,
			te.status,
			te.business_vertical,
			te.department,
			te.date_of_joining,
			te.zone,
			te.state,
			te.state_bifurcation,
			te.branch,
			te.company_email,
			te.designation,
			te.l1_manager,
			te.l2_manager,
			te.hr_manager,
			tle.course,
			tle.custom_start_date,
			tle.custom_assigned_by,
			tle.custom_end_date,
			tle.progress,
			tlqs.percentage,
			tlqs.custom_result as result,
			tlqr.question,
			tlqr.answer
		FROM `tabLMS Enrollment` tle
		LEFT JOIN `tabEmployee` te ON te.user_id = tle.`member`
		LEFT JOIN `tabLMS Quiz Submission` tlqs ON tlqs.`member` = tle.`member` AND tlqs.course = tle.course
		LEFT JOIN `tabLMS Quiz Result` tlqr ON tlqr.parent = tlqs.name
		WHERE 1 = 1 {conditions}
	"""

	frappe.msgprint(query)
	data = frappe.db.sql(query, as_dict=True)
	x_data = []
	emp = None
	course = None

	for i in data:
		if i.emp_code != emp or i.course != course:
			emp = i.emp_code
			course = i.course
			x_data.append(i)
		else:
			temp = {
				"question": i.question,
				"answer": i.answer
			}
			x_data.append(temp)

	return x_data

# def get_data(filters):
# 	conditions = ""
# 	if filters.get("course"):
# 		conditions += " AND tle.course = '{0}'".format(filters.get("course"))

# 	query = """
# 				SELECT 
# 					te.name  as emp_code,
# 					te.employee_name as emp_name,
# 					te.status,
# 					te.business_vertical,
# 					te.department,
# 					te.date_of_joining,
# 					te.zone,
# 					te.state,
# 					te.state_bifurcation,
# 					te.branch,
# 					te.company_email,
# 					te.designation,
# 					te.l1_manager,
# 					te.l2_manager,
# 					te.hr_manager,
# 					tle.course,
# 					tle.custom_start_date,
# 					tle.custom_assigned_by,
# 					tle.custom_end_date,
# 					tle.progress,
# 					tlqs.percentage,
# 					tlqs.custom_result as result,
# 					tlqr.question,
# 					tlqr.answer
# 					FROM `tabLMS Enrollment` tle
# 					left join tabEmployee te on te.user_id = tle.`member`
# 					left join `tabLMS Quiz Submission` tlqs  on tlqs.`member`= tle.`member` and tlqs.course = tle.course
# 					left join `tabLMS Quiz Result` tlqr on tlqr.parent =tlqs.name
# 					where 1 = 1 {0}""".format(conditions)
					 

# 					# .format(conditions)
# 	frappe.msgprint(query)
# 	data = frappe.db.sql(query, as_dict=True)
# 	x_data = []
# 	emp = None
# 	course = None
# 	for i in data:
# 		# if i.certificate:
# 		# 	i['certificate']='Yes'
# 		# else:
# 		# 	i['certificate']= 'No'	

# 		if i.emp_code != emp or i.course != course:
# 			emp=i.emp_code
# 			course= i.course
# 			x_data.append(i)
# 		else:
# 			temp={}
# 			temp["question"]=i.question
# 			temp["answer"]= i.answer
# 			x_data.append(temp)

# 	# tlc.name as certificate,
# 	# left join `tabLMS Certificate` tlc on tlc.`member` = tle.`member` and tlc.course = tle.course 

# 	return x_data
	