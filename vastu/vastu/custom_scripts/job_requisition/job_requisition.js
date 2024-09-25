// frappe.ui.form.on('Job Requisition', {
// 	refresh: function(frm) {
// 		{
// 			if (frappe.user.has_role('Employee')){	
// 				$(".form-assignments").hide();
// 				$(".form-attachments").hide();
// 				$(".form-shared").hide();
// 				$(".form-tags").hide();
// 				$(".form-sidebar-stats").hide();
// 				$(".list-unstyled.sidebar-menu.text-muted").hide();
// 			}
// 		}
		
// 	},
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
            if (frappe.session.user == frm.doc.custom_zonal_branch_manager_id)
            {
                frm.set_df_property("status", "read_only", 0)
                frm.set_df_property("description", "read_only", 0)
            }
            else
            {
                frm.set_df_property("status", "read_only", 1)
                frm.set_df_property("description", "read_only", 1)
            }    
			
		}
		else{
			frm.set_df_property("status", "read_only", 1)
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


cur_frm.fields_dict["department"].get_query = function (doc) {
    return {
        filters: {
            department_name: ["not in", ["All Departments"]],
        },
    };
};