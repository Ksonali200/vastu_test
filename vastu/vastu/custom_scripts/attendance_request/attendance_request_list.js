frappe.listview_settings["Attendance Request"] = {
    onload: function (listview) {
        listview.page.add_inner_button(__('Task Interface'), () => {
        }).removeClass("btn-default").css({'color':'Black','font-weight': 'bold','background-color': '#7dcea0'});

    },
};
