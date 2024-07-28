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