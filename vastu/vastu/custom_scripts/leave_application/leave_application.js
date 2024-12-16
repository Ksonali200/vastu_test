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


// frappe.ui.form.on('Leave Application', {
//     validate: function(frm) {
//         if (!frm.confirmed_save) {
//             frappe.validated = false; // Stop the save process
//             frappe.confirm(
//                 'Are you sure you want to submit your resignation ?',
//                 function() {
//                     frm.confirmed_save = true; // Set a flag to avoid looping
//                     frm.save(); // Trigger save again
//                 },
//                 function() {
//                     frappe.msgprint('Save operation cancelled.');
//                 }
//             );
//         } else {
//             // Reset the flag for subsequent saves
//             frm.confirmed_save = false;
//         }
//     }
// });