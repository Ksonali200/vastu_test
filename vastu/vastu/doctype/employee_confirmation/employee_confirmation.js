// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Employee Confirmation', {

	confirmation_status: function (frm) {
		if (frm.doc.confirmation_status ==="Confirmed"){
			frm.set_df_property('key_achievement', 'reqd', 1);
			frm.set_df_property('functional_knowledge', 'reqd', 1);
			frm.set_df_property('discipline', 'reqd', 1);
			frm.set_df_property('externally_focused__customer_centric', 'reqd', 1);
			frm.set_df_property('execution__excellence', 'reqd', 1);
			frm.set_df_property('ethical__transparent', 'reqd', 1);
			frm.set_df_property('engaging__inclusive', 'reqd', 1);
			
		}
		else{
			frm.set_df_property('key_achievement', 'reqd', 0);
			frm.set_df_property('functional_knowledge', 'reqd', 0);
			frm.set_df_property('discipline', 'reqd', 0);
			frm.set_df_property('externally_focused__customer_centric', 'reqd', 0);
			frm.set_df_property('execution__excellence', 'reqd', 0);
			frm.set_df_property('ethical__transparent', 'reqd', 0);
			frm.set_df_property('engaging__inclusive', 'reqd',0);
		}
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