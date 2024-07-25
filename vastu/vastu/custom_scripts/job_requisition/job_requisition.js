// frappe.ui.form.on("Job Requisition", {
// 	onload:function(frm){
//         if( frm.doc.__islocal == 1){
//             frm.set_value("requested_by", frappe.session.user)
//         }
//         frm.refresh_field("requested_by");
//     }
// });



frappe.ui.form.on("Job Requisition", {
	onload:function(frm){
        if( frm.doc.__islocal == 1){
            frappe.call({
                method: "vastu.vastu.custom_scripts.job_requisition.job_requisition.get_emp_from_user",
                args: 
                {
                     user : frappe.session.user
                },
                callback: function(r) 
                {
                    if(r.message)
                    {
                        frm.set_value("requested_by", r.message) 
                        frm.refresh_field("requested_by");
                    }
                }
            })
        }
    },


});

frappe.ui.form.on("Job Requisition", {
    refresh(frm){
        if(frm.doc.posting_date){
			frm.set_value('expected_by', frappe.datetime.add_days(frm.doc.posting_date, 30));
		}
    },
    posting_date:function(frm){
		if(frm.doc.posting_date){
			frm.set_value('expected_by', frappe.datetime.add_days(frm.doc.posting_date, 30));
		}
	},
});

frappe.ui.form.on("Job Requisition", {
    refresh(frm){
        if (frappe.user.has_role('HR Manager')){
			frm.set_df_property("status", "read_only", 0)
            // frm.set_df_property("job_description", "read_only", 0)
            frm.set_df_property("description", "read_only", 0)
		}
		else{
			frm.set_df_property("status", "read_only", 1)
            // frm.set_df_property("job_description", "read_only", 1)
            frm.set_df_property("description", "read_only", 1)

		}
    },
   
});

frappe.ui.form.on("Job Requisition", {
    refresh(frm){
        if (frappe.user.has_role('Administrator')){
			frm.set_df_property("company", "hidden", 0)
		}
		else{
            frm.set_df_property("company", "hidden", 1)

		}
    },
   
});