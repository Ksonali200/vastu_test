frappe.listview_settings["Appraisal"] = {
    onload: function (listview) {
        if (frappe.user.has_role('HR Manager')){
            listview.page.add_inner_button(__('HR Manager'),function() {
                listview.filter_area.clear();

                listview.filter_area.add([['Appraisal', 'custom_hr_manager_', '=', frappe.session.user],['Appraisal', 'workflow_state', '=','Draft']]);
                listview.refresh();
            },__("Task Interface"));
        }

        if (frappe.user.has_role('L1 Manager')){
            listview.page.add_inner_button(__('L1 Manager'),function() {
                listview.filter_area.clear();

                listview.filter_area.add([['Appraisal', 'custom_l1_manager', '=', frappe.session.user],['Appraisal', 'workflow_state', '=','Pending With L1']]);
                listview.refresh();
            },__("Task Interface"));
        }

        if (frappe.user.has_role('L2 Manager')){
            

            listview.page.add_inner_button(__('L2 Manager'),function() {
                listview.filter_area.clear();
                listview.filter_area.add([['Appraisal', 'custom_l2_manager', '=', frappe.session.user],['Appraisal', 'workflow_state', '=','Pending With L2']]);
                listview.refresh();
            },__("Task Interface"));
        }

        if (frappe.user.has_role('Functional Head')){
            listview.filter_area.clear();

            listview.page.add_inner_button(__('Functional Head'),function() {
                listview.filter_area.add([['Appraisal', 'custom_functional_head', '=', frappe.session.user],['Appraisal', 'workflow_state', '=','Pending With Functional Head']]);
                listview.refresh();
            },__("Task Interface"));
        }
    },
};
        