// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt


frappe.ui.form.on('Vastu Settings', {
	refresh: function(frm) {
		frm.add_custom_button(__("Delete Old Job Offer Print Format"), function(){
			frm.call({
				method: "vastu.install.delete_custom_records",
				callback: function (r) {
					if (!r.exc) {
						frappe.msgprint("Records Deleted !!")
					}
				}
			})			
		  });
	}
});

frappe.ui.form.on('Vastu Settings', {
	add_tree_view_to_designation :function(frm) {

		frappe.call({
			method: "vastu.vastu.doctype.vastu_settings.vastu_settings.make_workorder_connection_link",
			callback: function(r) {
				frappe.msgprint("Tree View Added")
			}
		});
	},
	employee_confirmation_daily_reminder:function(frm){
		frappe.call({
			method: "vastu.vastu.scheduler.employee_confirmation_daily_reminder",
			callback: function(r) {
				frappe.msgprint("Tree View Added")
			}
		});
	},
	update_attendance:function(frm){
		console.log('******************')
		frappe.call({
			method: "vastu.vastu.scheduler.update_attendance_via_vs",
			args: {'attendance_date':frm.doc.attendance_date}
		});
	}
});
