import frappe
from datetime import datetime
from calendar import monthrange
from hrms.hr.doctype.leave_policy_assignment.leave_policy_assignment import LeavePolicyAssignment

class CustomLeavePolicyAssignment(LeavePolicyAssignment):
    def validate(self):
        self.set_dates()
        # self.validate_policy_assignment_overlap()
        self.warn_about_carry_forwarding()
    
    # ........................................For Leave Confirmation  on Live server Migration..............................................

    # def create_leave_allocation(self, annual_allocation, leave_details, date_of_joining):
    #     # Creates leave allocation for the given employee in the provided leave period
    #     carry_forward = self.carry_forward
    #     if self.carry_forward and not leave_details.is_carry_forward:
    #         carry_forward = 0

    #     new_leaves_allocated = self.get_new_leaves(annual_allocation, leave_details, date_of_joining)
        
    #     # allocation = frappe.get_doc(
    #     # 	dict(
    #     # 		doctype="Leave Allocation",
    #     # 		employee=self.employee,
    #     # 		leave_type=leave_details.name,
    #     # 		from_date=self.effective_from,
    #     # 		to_date=self.effective_to,
    #     # 		new_leaves_allocated=new_leaves_allocated,
    #     # 		leave_period=self.leave_period if self.assignment_based_on == "Leave Policy" else "",
    #     # 		leave_policy_assignment=self.name,
    #     # 		leave_policy=self.leave_policy,
    #     # 		carry_forward=carry_forward,
    #     # 	)
    #     # )
    #     # allocation.save(ignore_permissions=True)
    #     # allocation.submit()
    #     return 1 , new_leaves_allocated
    #     # return allocation.name, new_leaves_allocated






    def create_leave_allocation(self, annual_allocation, leave_details, date_of_joining):
        # Creates leave allocation for the given employee in the provided leave period
        carry_forward = self.carry_forward
        if self.carry_forward and not leave_details.is_carry_forward:
            carry_forward = 0


        # using Joining date fetch next month of first day
        first_day_next_month = next_month_first_date(date_of_joining)

        new_leaves_allocated = self.get_new_leaves(annual_allocation, leave_details, date_of_joining)
        if leave_details.name not in ["Privilege Leave for Confirmed Employees", "Privilege Leave for Employees on Probation"]:

            allocation = frappe.get_doc(
                dict(
                    doctype="Leave Allocation",
                    employee=self.employee,
                    leave_type=leave_details.name,
                    from_date=first_day_next_month,
                    to_date=self.effective_to,
                    new_leaves_allocated=new_leaves_allocated,
                    leave_period=self.leave_period if self.assignment_based_on == "Leave Policy" else "",
                    leave_policy_assignment=self.name,
                    leave_policy=self.leave_policy,
                    carry_forward=carry_forward,
                )
            )
            allocation.save(ignore_permissions=True)
            allocation.submit()
            return allocation.name, new_leaves_allocated
        else:
            return '1', new_leaves_allocated


    
def next_month_first_date(input_date):
    # Convert input string to a datetime object if it's a string
    if isinstance(input_date, str):
        input_date = datetime.strptime(input_date, "%Y-%m-%d")
    
    # Calculate next month
    if input_date.month == 12:
        next_month = 1
        year = input_date.year + 1
    else:
        next_month = input_date.month + 1
        year = input_date.year
    
    # The first date of the next month
    first_day_of_next_month = datetime(year, next_month, 1)
    return first_day_of_next_month

