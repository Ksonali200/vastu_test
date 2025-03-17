frappe.ui.form.on("Leave Application", {
    refresh(frm){
		
		if (frappe.user.has_role('Employee')) {
			frm.set_df_property("from_date","read_only",0)
			frm.set_df_property("to_date","read_only",0)
		}
        else{
			frm.set_df_property("from_date","read_only",1)
			frm.set_df_property("to_date","read_only",1)
		}
    },
});
	
   


frappe.ui.form.on('Leave Application', 'leave_type' ,function(frm,  cdt, cdn){
	if(frm.doc.leave_type =='Floating Holiday' || frm.doc.leave_type =='Wellness Leave'){
		frm.set_df_property("status","read_only",1)
	}
	else{
		frm.set_df_property("status","read_only",0)
	}
	frappe.call({
        method: "vastu.vastu.custom_scripts.leave_application.leave_application.fetch_floating_leaves",
        args: {
            'leave_type': frm.doc.leave_type,
        },
		callback: function (r) {
			
			frm.doc.custom_floating_leaves = [];
			for (let i = 0; i < r.message.custom_floating_leaves.length; i++) {

			frm.add_child('custom_floating_leaves', {
				'floating_leaves': r.message.custom_floating_leaves[i].floating_leaves,
				'date': r.message.custom_floating_leaves[i].date,
			})}
			
			frm.refresh_field('custom_floating_leaves')

		}
	});

})


// frappe.ui.form.on('Leave Application', {
// 	onload_post_render: function(frm){
// 		console.log(">>>>>>>>>>>>>>>>")
// 		setTimeout(function(){
// 			console.log("........................")
// 			$(".d-flex").css({'visibility':'hidden'});
// 			$(".row-index").css({'pointer-events':'none'});
// 			$(".btn-open-row").css({'pointer-events':'none'});
// 			$(".btn-open-row").css({'cursor':'none'});
// 			console.log("-----------------")
// 		})
// 		},
// });