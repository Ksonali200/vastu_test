frappe.listview_settings["Employee Absconding"] = {
    onload: function (listview) {
		if (frappe.user.has_role('L1 Manager')){
			listview.page.add_inner_button(__('L1 Manager'),function() {
				listview.filter_area.clear();
				listview.filter_area.add([['Employee Absconding', 'custom_l1_manager', '=', frappe.session.user],['Employee Absconding', 'workflow_state', '=','Draft']]);
				listview.refresh();
			},__("Task Interface"));
		}

		if (frappe.user.has_role('L2 Manager')){
			listview.page.add_inner_button(__('L2 Manager'),function() {
				listview.filter_area.clear();
				listview.filter_area.add([['Employee Absconding', 'custom_l2_manager', '=', frappe.session.user],['Employee Absconding', 'workflow_state', '=','Draft']]);
				listview.refresh();
			},__("Task Interface"));
		}

		if (frappe.user.has_role('HR Manager')){
			listview.page.add_inner_button(__('HR Manager'),function() {
				listview.filter_area.clear();
				listview.filter_area.add([['Employee Absconding', 'custom_hr_manager', '=', frappe.session.user],['Employee Absconding', 'workflow_state', '=','Pending With HR From L1']]);
				listview.refresh();
			},__("Task Interface"));
		}

        if (frappe.user.has_role('HR Manager')){
			listview.page.add_inner_button(__('HR Manager'),function() {
				listview.filter_area.clear();
				listview.filter_area.add([['Employee Absconding', 'custom_hr_manager', '=', frappe.session.user],['Employee Absconding', 'workflow_state', '=','Pending With HR From L2']]);
				listview.refresh();
			},__("Task Interface"));
		}

        // if (frappe.user.has_role('HR Manager')){
		// 	listview.page.add_inner_button(__('HR Manager'),function() {
		// 		listview.filter_area.add([['Employee Absconding', 'custom_hr_manager', '=', frappe.session.user],['Employee Absconding', 'workflow_state', '=','Submitted']]);
		// 		listview.refresh();
		// 	},__("Task Interface"));
		// }
        

        },
};
