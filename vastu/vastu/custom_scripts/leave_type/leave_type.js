frappe.ui.form.on('Leave Type', {
    custom_update_floating_leaves: function(frm){
        frappe.call({
            method: "vastu.vastu.custom_scripts.leave_type.leave_type.update_floating_leaves",
            args: {'doc':frm.doc.name},
            
            callback: function (r) {

                frm.refresh_field('custom_floating_leaves')
                
            },
        });

    },

})