import frappe
from frappe import _
from frappe.utils import flt, getdate, formatdate
from hrms.hr.doctype.leave_allocation.leave_allocation import (
    LeaveAllocation,
    get_leave_allocation_for_period,
    OverAllocationError,
)
from hrms.hr.utils import create_additional_leave_ledger_entry, get_leave_period
from frappe.utils import get_link_to_form


class CustomLeaveAllocation(LeaveAllocation):
    def validate_leave_allocation_days(self):
        """Allow total allocation up to max_leaves_allowed + carry_forward"""
        company = frappe.db.get_value("Employee", self.employee, "company")
        leave_period = get_leave_period(self.from_date, self.to_date, company)
        max_leaves_allowed = frappe.db.get_value("Leave Type", self.leave_type, "max_leaves_allowed") or 0
        carry_forwarded_leaves = flt(self.unused_leaves) or 0

        if max_leaves_allowed > 0:
            leave_allocated = 0
            if leave_period:
                leave_allocated = get_leave_allocation_for_period(
                    self.employee,
                    self.leave_type,
                    leave_period[0].from_date,
                    leave_period[0].to_date,
                    exclude_allocation=self.name,
                )

            leave_allocated += flt(self.new_leaves_allocated)
            # frappe.throw(f"leave_allocated : {leave_allocated}")
            # ✅ Now allow up to (max_leaves_allowed + carry_forward)
            if self.total_leaves_allocated > (max_leaves_allowed + carry_forwarded_leaves):
                frappe.throw(
                    _(
                        "Total allocated leaves ({0}) exceed allowed limit ({1}) "
                        "for {2} leave type for employee {3} in the period. "
                        "(Includes Carry Forward: {4})"
                    ).format(
                        leave_allocated,
                        max_leaves_allowed + carry_forwarded_leaves,
                        self.leave_type,
                        self.employee,
                        carry_forwarded_leaves,
                    ),
                    title=_("Over Allocation Error"),
                )

    @frappe.whitelist()
    def allocate_leaves_manually(self, new_leaves, from_date=None):
        # frappe.throw(f"HIIIIIIIIIIIII")
        # Check if allocation is within the leave period
        if from_date and not (getdate(self.from_date) <= getdate(from_date) <= getdate(self.to_date)):
            frappe.throw(
                _("Cannot allocate leaves outside the allocation period {0} - {1}").format(
                    frappe.bold(formatdate(self.from_date)), frappe.bold(formatdate(self.to_date))
                ),
                title=_("Invalid Dates"),
            )

        # Current total leaves including carry forward
        new_allocation = flt(self.total_leaves_allocated) + flt(new_leaves)
        
        # Current allocation excluding carry forward
        new_allocation_without_cf = flt(
            flt(self.get_existing_leave_count()) + flt(new_leaves),
            self.precision("total_leaves_allocated"),
        )

        # Fetch max leaves allowed from Leave Type
        max_leaves_allowed = frappe.db.get_value("Leave Type", self.leave_type, "max_leaves_allowed")
        
        # Fetch maximum carry forward allowed
        max_cf = frappe.db.get_value("Leave Type", self.leave_type, "maximum_carry_forwarded_leaves") or 0

        # Total maximum leaves including carry forward
        total_max_allowed = max_leaves_allowed + max_cf if max_leaves_allowed > 0 else 0

        # Ensure new allocation does not exceed total maximum
        if new_allocation > total_max_allowed and total_max_allowed > 0:
            new_allocation = total_max_allowed

        # Fetch annual allocation from Leave Policy
        annual_allocation = frappe.db.get_value(
            "Leave Policy Detail",
            {"parent": self.leave_policy, "leave_type": self.leave_type},
            "annual_allocation",
        )
        annual_allocation = flt(annual_allocation, self.precision("total_leaves_allocated"))

        # Check if allocation without carry forward is within annual allocation
        if new_allocation != self.total_leaves_allocated and new_allocation_without_cf <= annual_allocation:
            self.db_set("total_leaves_allocated", new_allocation, update_modified=False)

            # Use the provided date or today's date
            date = from_date or frappe.flags.current_date or getdate()
            create_additional_leave_ledger_entry(self, new_leaves, date)

            text = _("{0} leaves were manually allocated by {1} on {2}").format(
                frappe.bold(new_leaves), frappe.session.user, frappe.bold(formatdate(date))
            )
            self.add_comment(comment_type="Info", text=text)
            frappe.msgprint(
                _("{0} leaves allocated successfully").format(frappe.bold(new_leaves)),
                indicator="green",
                alert=True,
            )
        else:
            msg = _("Total leaves allocated cannot exceed annual allocation of {0} plus carry forward of {1}.").format(
                frappe.bold(_(annual_allocation)), frappe.bold(_(max_cf))
            )
            msg += "<br><br>"
            msg += _("Reference: {0}").format(get_link_to_form("Leave Policy", self.leave_policy))
            frappe.throw(msg, title=_("Annual Allocation Exceeded"))

