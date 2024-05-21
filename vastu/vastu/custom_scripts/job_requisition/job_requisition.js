frappe.ui.form.on("Job Requisition", {
	onload:function(frm){
        if( frm.doc.__islocal == 1){
            frm.set_value("requested_by", frappe.session.user)
        }
        frm.refresh_field("requested_by");
    }
});




