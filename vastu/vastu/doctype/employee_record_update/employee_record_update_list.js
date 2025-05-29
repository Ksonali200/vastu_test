frappe.listview_settings["Employee Record Update"] = {
    onload: function (listview) {
		if (frappe.user.has_role('HR Manager')){
			listview.page.add_inner_button(__('HR Manager'),function() {
				listview.filter_area.add([['Employee Record Update', 'hr_manager', '=', frappe.session.user],['Employee Record Update', 'workflow_state', '=','Pending With HR']]);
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
                show_bulk_reassign_dialog(selected, listview, "Employee Record Update");
            });
        }
    },
};