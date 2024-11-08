frappe.ui.form.on('Attendance Request', {
	refresh: function(frm) {
		{
            if (frappe.user.has_role('Employee') && !frappe.user.has_role('HR Manager')){
                $(".form-assignments").hide();
                $(".form-attachments").hide();
                $(".form-shared").hide();
                $(".form-tags").hide();
                $(".form-sidebar-stats").hide();
                $(".list-unstyled.sidebar-menu.text-muted").hide();
            }
		}
		
	},
});	