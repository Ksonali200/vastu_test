// frappe.listview_settings["Employee Pre Joining"] = {
//     onload: function (listview) {
//         if (frappe.user.has_role('Applicant')){
// 			listview.page.add_inner_button(__('L1 Manager'),function() {
// 				listview.filter_area.add([['Employee Pre Joining', 'custom_l1_manager', '=', frappe.session.user],['Employee Pre Joining', 'workflow_state', '=','Draft']]);
// 				listview.refresh();
// 			},__("Task Interface"));
// 		}
//     },
// };