frappe.listview_settings["Employee Transfer"] = {
    onload: function (listview) {
        if (frappe.user.has_role('L1 Manager')){
			listview.page.add_inner_button(__('L1 Manager'),function() {
				listview.filter_area.clear();
				listview.filter_area.add([['Employee Transfer', 'custom_l1_manager', '=', frappe.session.user],['Employee Transfer', 'workflow_state', '=','Draft']]);
				listview.refresh();
			},__("Task Interface"));
		}

        if (frappe.user.has_role('L1 Manager')){
			listview.page.add_inner_button(__('New L1 Manager'),function() {
				listview.filter_area.clear();
				listview.filter_area.add([['Employee Transfer', 'custom_new_l1_manager', '=', frappe.session.user],['Employee Transfer', 'workflow_state', '=','Draft']]);
				listview.refresh();
			},__("Task Interface"));
		}

		if (frappe.user.has_role('L2 Manager')){
			listview.page.add_inner_button(__('L2 Manager'),function() {
				listview.filter_area.clear();
				listview.filter_area.add([['Employee Transfer', 'custom_l2_manager', '=', frappe.session.user],['Employee Transfer', 'workflow_state', '=','Pending With L2']]);
				listview.refresh();
			},__("Task Interface"));
		}

        if (frappe.user.has_role('L2 Manager')){
			listview.page.add_inner_button(__('New L2 Manager'),function() {
				listview.filter_area.clear();
				listview.filter_area.add([['Employee Transfer', 'custom_new_l2_manager', '=', frappe.session.user],['Employee Transfer', 'workflow_state', '=','Pending With L2']]);
				listview.refresh();
			},__("Task Interface"));
		}

		if (frappe.user.has_role('HR Manager')){
			listview.page.add_inner_button(__('HR Manager'),function() {
				listview.filter_area.clear();
				listview.filter_area.add([['Employee Transfer', 'custom_hr_manager', '=', frappe.session.user],['Employee Transfer', 'workflow_state', '=','Pending With HR']]);
				listview.refresh();
			},__("Task Interface"));
		}
		if (frappe.user_roles.includes("HR Manager") || frappe.user_roles.includes("System Manager")) {
            listview.page.add_actions_menu_item(__('Bulk Reassign'), () => {
                const selected = listview.get_checked_items();
                if (!selected.length) {
                    frappe.msgprint(__('Please select at least one Employee Resignation'));
                    return;
                }
                show_bulk_reassign_dialog(selected, listview, "Employee Transfer");
            });
        }
    },
};