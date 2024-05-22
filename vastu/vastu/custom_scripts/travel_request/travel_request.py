from curses import KEY_REPLACE
import frappe

from datetime import datetime, timedelta

def on_submit(doc,method):
    for i in doc.itinerary:
        print(type(i.departure_date))
        print(type(doc.custom_joining_date))



        start_date =  datetime.strptime(doc.custom_joining_date, '%Y-%m-%d')
        end_date = datetime.strptime(i.departure_date , '%Y-%m-%d %H:%M:%S')

    
       
        date_list = []
        for start, end in generate_4_year_blocks(start_date, end_date):
            temp = []
            temp.append(start)
            temp.append(end)
            date_list.append(temp)
        print(date_list)

        travel_list = frappe.get_all("Travel Request", filters={"employee" : doc.employee, "docstatus": 1})
        travel_data_list = []
        for tlist in travel_list:
            tDoc = frappe.get_doc("Travel Request", tlist.name)
            for t in tDoc.itinerary:
                if t.departure_date >= date_list[-1][0] and t.departure_date <= date_list[-1][1] and t.parent != doc.name:
                    travel_data_list.append(t)

        print("...............",travel_data_list)            
        if len(travel_data_list) >= 2:
            frappe.throw("Travel limit exceeded for employee {0}".format(doc.employee_name))
  



def generate_4_year_blocks(start_date, end_date):
    current_date = start_date
    while current_date < end_date:
        next_date = current_date + timedelta(days=365*4)  # Add 4 years
        yield current_date, next_date
        current_date = next_date

