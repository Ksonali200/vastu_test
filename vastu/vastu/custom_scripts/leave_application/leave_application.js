frappe.ui.form.on("Leave Application", {
    refresh(frm){
        
        if (frappe.user.has_role('L1 Manager') && frappe.user.has_role('L2 Manager')){
            alert(".............ttt")
			frm.set_df_property("status", "allow_on_submit", 0)
		}
        
		else{
            alert(".......oo")
			frm.set_df_property("status", "allow_on_submit", 1)

		}
    },
   
});