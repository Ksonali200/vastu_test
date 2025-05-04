frappe.listview_settings["Job Requisition"] = {
    onload: function (listview) {
        if (frappe.user.has_role('Hiring Manager')){
			listview.page.add_inner_button(__('Hiring Manager'),function() {
				listview.filter_area.clear();
				listview.filter_area.add([['Job Requisition', 'custom_requested_by_email', '=', frappe.session.user],['Job Requisition', 'workflow_state', '=','Draft']]);
				listview.refresh();
			},__("Task Interface"));
		}
        if (frappe.user.has_role('HR Manager')){
			listview.filter_area.clear();
			listview.page.add_inner_button(__('HR Manager'),function() {
				listview.filter_area.add([['Job Requisition', 'custom_zonal_branch_manager_id', '=', frappe.session.user],['Job Requisition', 'workflow_state', '=','Send for Approval']]);
				listview.refresh();
			},__("Task Interface"));
		}
    },
};