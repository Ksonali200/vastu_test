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
	# quetion = frappe.get_all("LMS Question",fields=["*"])
	# for i in quetion:
	# 	if "div" in i.question:
	# 		soup = BeautifulSoup(i.question, 'html.parser')
	# 		x = soup.p.text
	# 	else:
	# 		x = i.question
	# 	columns.append(
	# 		{
	# 		"fieldname": x,
	# 		"label": x,
	# 		"fieldtype": "Data",
	# 		"width": 300,
	# 	}
	# 	)
	# print("...........",columns)
	return columns

def get_data(filter):
	
	query = """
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
					left join tabEmployee te on te.user_id = tle.`member`
					left join `tabLMS Quiz Submission` tlqs  on tlqs.`member`= tle.`member` and tlqs.course = tle.course
					left join `tabLMS Quiz Result` tlqr on tlqr.parent =tlqs.name"""
				
	# print(".....dddd...",query)
	data = frappe.db.sql(query, as_dict=True)
	# print("....0000000000000",data)
	x_data = []
	emp = None
	course = None
	for i in data:
		# if i.certificate:
		# 	i['certificate']='Yes'
		# else:
		# 	i['certificate']= 'No'	

		if i.emp_code != emp or i.course != course:
			emp=i.emp_code
			course= i.course
			x_data.append(i)
		else:
			temp={}
			temp["question"]=i.question
			temp["answer"]= i.answer
			x_data.append(temp)

	# tlc.name as certificate,
	# left join `tabLMS Certificate` tlc on tlc.`member` = tle.`member` and tlc.course = tle.course 
	



	
	# y_data=[]
	# for ii in data:
	# 	x_temp = {}
	# 	x_temp["emp_code"] = ii.emp_code
	# 	x_temp["course"] = ii.course
	# 	y_data.append(x_temp)
	# print(".................................1111",y_data)
	# yy_data = []
	# seen = set()

	# for item in y_data:
	# 	# Create a tuple of 'emp_code' and 'course' to use as a unique identifier
	# 	identifier = (item['emp_code'], item['course'])
		
	# 	# Add to result if not seen before
	# 	if identifier not in seen:
	# 		seen.add(identifier)
	# 		yy_data.append(item)
	# # yy_data = list(set(y_data))
	# print("................22222222",yy_data)
	
	# for ii in yy_data:
	# 	print("......................iiiiiiiiiiiiiiiii",ii)
	# 	temp = {}
	# 	for i in data:
	# 		print(333333333333333,i)
	# 		print("....ii_emp_code",ii.get("emp_code"))
	# 		# print("............i_course",i.course)
	# 		# print("........i_code",i.emp_code)
	# 		# print("........ii_course",ii.course)
	# 		if i.emp_code == ii.get("emp_code") and i.course == ii.get("course"):
	# 			print(44444444444444444444444)
	# 			temp["emp_code"] = i.emp_code
	# 			temp["emp_name"] = i.emp_name
	# 			temp["status"] = i.status 
	# 			temp["business_vertical"] = i.business_vertical
	# 			temp["department"] = i.department
	# 			temp["date_of_joining"] = i.date_of_joining
	# 			temp["zone"] = i.zone
	# 			temp["state"] = i.state
	# 			temp["state_bifurcation"] = i.state_bifurcation
	# 			temp["branch"] = i.branch
	# 			temp["company_email"] = i.company_email
	# 			temp["designation"] = i.designation
	# 			temp["l1_manager"] = i.l1_manager
	# 			temp["l2_manager"] = i.l2_manager
	# 			temp["hr_manager"] = i.hr_manager
	# 			temp["course"] = i.course
	# 			temp["custom_start_date"] = i.custom_start_date
	# 			temp["custom_assigned_by"] = i.custom_assigned_by
	# 			temp["progress"] = i.progress
	# 			temp["score"] = i.score
	# 			temp["result"] = i.result
	# 			for j in data:
	# 				if i.emp_code == j.emp_code and i.course == j.course:
	# 					temp[j.question] = j.answer 
					
	# 	x_data.append(temp)
			
	
	return x_data
