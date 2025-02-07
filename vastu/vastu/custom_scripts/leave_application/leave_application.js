frappe.ui.form.on("Leave Application", {
    refresh(frm){
		if (frappe.user.has_role('Employee')) {
			frm.set_df_property("from_date","read_only",0)
			frm.set_df_property("to_date","read_only",0)
		}
        else{
			frm.set_df_property("from_date","read_only",1)
			frm.set_df_property("to_date","read_only",1)
		}
    },
});
	
   

frappe.ui.form.on('Leave Application', {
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

frappe.ui.form.on('Leave Application', 'leave_type' ,function(frm,  cdt, cdn){
	if(frm.doc.leave_type =='Floating Holiday' || frm.doc.leave_type =='Wellness Leave'){
		frm.set_df_property("status","read_only",1)
	}
	else{
		frm.set_df_property("status","read_only",0)
	}
	frappe.call({
        method: "vastu.vastu.custom_scripts.leave_application.leave_application.fetch_floating_leaves",
        args: {
            'leave_type': frm.doc.leave_type,
        },
		callback: function (r) {
			
			frm.doc.custom_floating_leaves = [];
			for (let i = 0; i < r.message.custom_floating_leaves.length; i++) {

			frm.add_child('custom_floating_leaves', {
				'floating_leaves': r.message.custom_floating_leaves[i].floating_leaves,
				'date': r.message.custom_floating_leaves[i].date,
			})}
			
			frm.refresh_field('custom_floating_leaves')

		}
	});

})
