frappe.listview_settings["Employee Record Update"] = {
    onload: function (listview) {
		if (frappe.user.has_role('HR Manager')){
			listview.page.add_inner_button(__('HR Manager'),function() {
				listview.filter_area.add([['Employee Record Update', 'hr_manager', '=', frappe.session.user],['Employee Record Update', 'workflow_state', '=','Pending With HR']]);
				listview.refresh();
			},__("Task Interface"));
		}
        
    },
};
        