// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('Zone',{
	setup: function(frm){

		cur_frm.fields_dict['entity_manager'].grid.get_field('manager').get_query = function(doc, cdt, cdn) {
			var child = locals[cdt][cdn]; 
			return{ 
				query:"vastu.vastu.doctype.zone.zone.role_wise_users",
				filters:{
						 'role': "HR Manager",
						 'enabled': 1,
				        } 
			}
	}
}
});


