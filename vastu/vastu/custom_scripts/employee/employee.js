frappe.ui.form.on("Employee",{
	date_of_joining:function(frm){
		if(frm.doc.date_of_joining){
			frm.set_value('final_confirmation_date', frappe.datetime.add_months(frm.doc.date_of_joining, 12));
		}
	}

});


cur_frm.fields_dict["designation"].get_query = function(doc){
	return {
		filters: {
			'is_group': 0,
	    }
	}
};