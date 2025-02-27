frappe.listview_settings["Attendance Request"] = {
    onload: function (listview) {
		if (frappe.user.has_role('L1 Manager')){
			listview.page.add_inner_button(__('L1 Manager'),function() {
				listview.filter_area.add([['Attendance Request', 'custom_l1_manager', '=', frappe.session.user],['Attendance Request', 'workflow_state', '=','Pending With L1']]);
				listview.refresh();
			},__("Task Interface"));
		}
        
    },
};
