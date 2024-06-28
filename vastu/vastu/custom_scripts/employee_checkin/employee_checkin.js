frappe.ui.form.on("Employee Checkin",{
	setup:function(frm){
		frm.set_df_property("shift", "read_only",0);
	},
	employee:function(frm){
		frm.set_df_property("shift", "read_only",0);
		if(frm.doc.employee){
			fetch_shift(frm)
		}
	},
	refresh:function(frm){
		frm.set_df_property("shift", "read_only",0);
		if(frm.doc.employee){
			fetch_shift(frm)
		}
	}
});



function fetch_shift(frm){
	frappe.call({
        method: "vastu.vastu.custom_scripts.employee_checkin.employee_checkin.fetch_emp_shift",
        args: 
        {
        	employee:frm.doc.employee
        },
        callback: function(r) 
        {
            if(r.message)
            {
            	frm.set_value('shift',r.message)
			}
		}
	});
}