// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Employee Confirmation', {
	// refresh: function(frm) {

	// }
	confirmation_status: function (frm) {
		if (frm.doc.confirmation_status ==="Confirm"){
			frm.set_df_property('key_achievement', 'reqd', 1);
			frm.set_df_property('functional_knowledge', 'reqd', 1);
			frm.set_df_property('discipline', 'reqd', 1);
			frm.set_df_property('vastu_values', 'reqd', 1);
		}
		else{
			frm.set_df_property('key_achievement', 'reqd', 0);
			frm.set_df_property('functional_knowledge', 'reqd', 0);
			frm.set_df_property('discipline', 'reqd', 0);
			frm.set_df_property('vastu_values', 'reqd', 0);
		}
	}
});


cur_frm.fields_dict["employee"].get_query = function (doc) {
	return {
		filters: {
			status: ["not in", ["Left","Inactive","Suspended"]],
		},
	};
};