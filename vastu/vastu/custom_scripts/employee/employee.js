frappe.ui.form.on("Employee",{
	date_of_joining:function(frm){
		if(frm.doc.date_of_joining){
			frm.set_value('final_confirmation_date', frappe.datetime.add_months(frm.doc.date_of_joining, 12));
		}
	},
	branch:function(frm){

		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_branch",
			args: {
				branch:frm.doc.branch,
				company:frm.doc.company
			},
			callback: function (r) {
				frm.set_value('branch_cost_center',r.message)
			},
		});
	},
	l1_manager:function(frm){

		frappe.call({
			method: "vastu.vastu.custom_scripts.employee.employee.get_reports_to",
			args: {
				user:frm.doc.l1_manager,
			},
			callback: function (r) {
				frm.set_value('reports_to',r.message)
			},
		});

	}
});


cur_frm.fields_dict["designation"].get_query = function(doc){
	return {
		filters: {
			'is_group': 0,
	    }
	}
};


cur_frm.fields_dict["l1_manager"].get_query = function(doc){
	return {
		query:"vastu.vastu.custom_scripts.employee.employee.role_wise_users",
		filters: {
			'role': "L1 Manager",
		}
	}
}

cur_frm.fields_dict["l2_manager"].get_query = function(doc){
	return {
		query:"vastu.vastu.custom_scripts.employee.employee.role_wise_users",
		filters: {
			'role': "L2 Manager",
		}
	}
}

cur_frm.fields_dict["hr_manager"].get_query = function(doc){
	return {
		query:"vastu.vastu.custom_scripts.employee.employee.role_wise_users",
		filters: {
			'role': "HR Manager",
		}
	}
}

