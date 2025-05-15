// frappe.ui.form.on('Employee Confirmation', {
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

frappe.ui.form.on('Employee Confirmation', {
	refresh: function(frm){
		if(frm.doc.l1_manager == frappe.session.user){
			frm.set_df_property('final_confirmation_date','read_only',1);
		}
	}
});

frappe.ui.form.on('Employee Confirmation', {

	confirmation_status: function (frm) {
		// if (frm.doc.confirmation_status ==="Confirmed"){
			frm.set_df_property('key_achievement', 'reqd', 1);
			frm.set_df_property('functional_knowledge', 'reqd', 1);
			frm.set_df_property('discipline', 'reqd', 1);
			frm.set_df_property('externally_focused_customer_centric', 'reqd', 1);
			frm.set_df_property('execution_excellence', 'reqd', 1);
			frm.set_df_property('ethical_transparent', 'reqd', 1);
			frm.set_df_property('engaging_inclusive', 'reqd', 1);
			
		// }
		// else{
		// 	frm.set_df_property('key_achievement', 'reqd', 0);
		// 	frm.set_df_property('functional_knowledge', 'reqd', 0);
		// 	frm.set_df_property('discipline', 'reqd', 0);
		// 	frm.set_df_property('externally_focused_customer_centric', 'reqd', 0);
		// 	frm.set_df_property('execution_excellence', 'reqd', 0);
		// 	frm.set_df_property('ethical_transparent', 'reqd', 0);
		// 	frm.set_df_property('engaging_inclusive', 'reqd',0);
		// }
	},

	refresh:function(frm){
		if (frm.doc.workflow_state =="Draft" || frm.doc.workflow_state == "Rejected by L2"){
			frm.set_df_property('l1_additional_feedback', 'reqd', 1);
			frm.set_df_property('l2_additional_feedback', 'reqd', 0);
			frm.set_df_property('l2_additional_feedback', 'read_only', 1);
		}
		if (frm.doc.workflow_state =="Pending With L2" || frm.doc.workflow_state =="Rejected by HR"){
			frm.set_df_property('l2_additional_feedback', 'reqd', 1);
			frm.set_df_property('l2_additional_feedback', 'read_only', 0);
			frm.set_df_property('l1_additional_feedback', 'reqd', 0);
			frm.set_df_property('l1_additional_feedback', 'read_only', 1);
		}
		if (frm.doc.workflow_state =="Pending With HR"){
			frm.set_df_property('l2_additional_feedback', 'reqd', 0);
			frm.set_df_property('l1_additional_feedback', 'reqd', 0);
			frm.set_df_property('l1_additional_feedback', 'read_only', 1);
			frm.set_df_property('l2_additional_feedback', 'read_only', 1);
		}
	}

});


cur_frm.fields_dict["employee"].get_query = function (doc) {
	return {
		filters: {
			status: ["not in", ["Left","Inactive","Suspended"]],
			confirmation_status : ["not in", ["Confirmed"]]
		},
	};
};