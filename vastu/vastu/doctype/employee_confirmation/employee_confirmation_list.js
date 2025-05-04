frappe.listview_settings["Employee Confirmation"] = {
    onload: function (listview) {

		if (frappe.user.has_role('L1 Manager')){
			listview.page.add_inner_button(__('L1 Manager'),function() {
				listview.filter_area.clear();
				listview.filter_area.add([['Employee Confirmation', 'l1_manager', '=', frappe.session.user],['Employee Confirmation', 'docstatus', '=','Draft']]);
				listview.refresh();
			},__("Task Interface"));
		}

		if (frappe.user.has_role('HR Manager')){
			listview.page.add_inner_button(__('HR Manager'),function() {
				listview.filter_area.clear();
				listview.filter_area.add([['Employee Confirmation', 'hr_manager', '=', frappe.session.user],['Employee Confirmation', 'workflow_state', '=','Pending With HR']]);
				listview.refresh();
			},__("Task Interface"));
		}
        
    },
};	



