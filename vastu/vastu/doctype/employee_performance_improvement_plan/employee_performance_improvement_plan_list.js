frappe.listview_settings["Employee Performance Improvement Plan"] = {
    onload: function (listview) {
		if (frappe.user.has_role('HR Manager')){
			listview.page.add_inner_button(__('HR Manager'),function() {
				listview.filter_area.add([['Employee Performance Improvement Plan', 'hr_manager', '=', frappe.session.user],['Employee Performance Improvement Plan', 'workflow_state', '=','Draft']]);
				listview.refresh();
			},__("Task Interface"));
		}
		if (frappe.user_roles.includes("HR Manager") || frappe.user_roles.includes("System Manager")) {
            listview.page.add_button(__('Bulk Reassign'), () => {
                const selected = listview.get_checked_items();
                if (!selected.length) {
                    frappe.msgprint(__('Please select at least one Employee Performance Improvement Plan'));
                    return;
                }
                show_bulk_reassign_dialog(selected, listview, "Employee Performance Improvement Plan");
            });
        }
    },
};