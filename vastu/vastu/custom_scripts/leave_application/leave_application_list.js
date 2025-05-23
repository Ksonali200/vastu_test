frappe.listview_settings["Leave Application"] = {
	add_fields: [
		"leave_type",
		"employee",
		"employee_name",
		"total_leave_days",
		"from_date",
		"to_date",
	],
	has_indicator_for_draft: 1,
	get_indicator: function (doc) {
		const status_color = {
			Approved: "green",
			Rejected: "red",
			Open: "orange",
			Draft: "red",
			Cancelled: "red",
			Submitted: "blue",
		};
		const status =
			!doc.docstatus && ["Approved", "Rejected"].includes(doc.status) ? "Draft" : doc.status;
		return [__(status), status_color[status], "status,=," + doc.status];
	},

    onload: function (listview) {

		if (frappe.user.has_role('L1 Manager')){
			listview.page.add_inner_button(__('L1 Manager'),function() {
				listview.filter_area.clear();
				listview.filter_area.add([['Leave Application', 'custom_l1_manager', '=', frappe.session.user],['Leave Application', 'workflow_state', '=','Pending With L1']]);
				listview.refresh();
			},__("Task Interface"));
		}

		if (frappe.user.has_role('L2 Manager')){
			listview.page.add_inner_button(__('L2 Manager'),function() {
				listview.filter_area.clear();
				listview.filter_area.add([['Leave Application', 'custom_l2_manager', '=', frappe.session.user],['Leave Application', 'workflow_state', '=','Pending With L2']]);
				listview.refresh();
			},__("Task Interface"));
		}

		if (frappe.user.has_role('HR Manager')){
			listview.page.add_inner_button(__('HR Manager'),function() {
				listview.filter_area.clear();
				listview.filter_area.add([['Leave Application', 'custom_hr_manager', '=', frappe.session.user],['Leave Application', 'workflow_state', '=','Pending With HR']]);
				listview.refresh();
			},__("Task Interface"));
		}

        // listview.page.add_inner_button(__('L1 Manager'),function() {
		// 	listview.filter_area.add([['Leave Application', 'custom_l1_manager', '=', frappe.session.user],['Leave Application', 'workflow_state', '=','Pending With L1']]);
        //     listview.refresh();
        // },__("Task Interface"));

		// listview.page.add_inner_button(__('L2 Manager'),function() {
		// 	listview.filter_area.add([['Leave Application', 'custom_l2_manager', '=', frappe.session.user],['Leave Application', 'workflow_state', '=','Pending With L2']]);
        //     listview.refresh();
        // },__("Task Interface"));

		// listview.page.add_inner_button(__('HR Manager'),function() {
		// 	listview.filter_area.add([['Leave Application', 'custom_hr_manager', '=', frappe.session.user],['Leave Application', 'workflow_state', '=','Pending With HR']]);
        //     listview.refresh();
        // },__("Task Interface"));
		if (frappe.user_roles.includes("HR Manager") || frappe.user_roles.includes("System Manager")) {
            listview.page.add_actions_menu_item(__('Bulk Reassign'), () => {
                const selected = listview.get_checked_items();
                if (!selected.length) {
                    frappe.msgprint(__('Please select at least one Employee Resignation'));
                    return;
                }
                show_bulk_reassign_dialog(selected, listview, "Leave Application");
            });
        }
    },
};	



