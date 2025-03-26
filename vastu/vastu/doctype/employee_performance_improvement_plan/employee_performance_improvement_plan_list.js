frappe.listview_settings["Employee Performance Improvement Plan"] = {
    onload: function (listview) {
		if (frappe.user.has_role('HR Manager')){
			listview.page.add_inner_button(__('HR Manager'),function() {
				listview.filter_area.add([['Employee Performance Improvement Plan', 'hr_manager', '=', frappe.session.user],['Employee Performance Improvement Plan', 'workflow_state', '=','Draft']]);
				listview.refresh();
			},__("Task Interface"));
		}
    },
};