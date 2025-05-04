// frappe.ui.form.on('Branch', 'zone' ,function(frm,  cdt, cdn){
    
// 	frappe.call({
// 		// doc : frm.doc,
//         method: "vastu.vastu.custom_scripts.branch.branch.fetch_entity_manager",
//         args: {
//             'zone': frm.doc.zone,
//         },
// 		callback: function (r) {
			
// 			// fetch_entity_manager Table

// 			frm.doc.custom_entity_manager = [];
// 			for (let i = 0; i < r.message.entity_manager.length; i++) {
// 			frm.add_child('custom_entity_manager', {
// 				'company': r.message.entity_manager[i].company,
// 				'cost_center': r.message.entity_manager[i].cost_center,
// 				'manager': r.message.entity_manager[i].manager,
// 				'manager_name': r.message.entity_manager[i].manager_name,
// 				'company_email': r.message.entity_manager[i].company_email,
// 			})}

// 			frm.refresh_field('custom_entity_manager')
// 		}
// 	});

// })

frappe.ui.form.on('Branch', 'state' ,function(frm,  cdt, cdn){
    
	frappe.call({
		// doc : frm.doc,
        method: "vastu.vastu.custom_scripts.branch.branch.fetch_entity_manager",
        args: {
            'state': frm.doc.state,
        },
		callback: function (r) {
			
			// fetch_entity_manager Table

			frm.doc.custom_entity_manager = [];
			for (let i = 0; i < r.message.entity_manager.length; i++) {
			frm.add_child('custom_entity_manager', {
				'company': r.message.entity_manager[i].company,
				'cost_center': r.message.entity_manager[i].cost_center,
				'manager': r.message.entity_manager[i].manager,
				'manager_name': r.message.entity_manager[i].manager_name,
				'company_email': r.message.entity_manager[i].company_email,
			})}

			frm.refresh_field('custom_entity_manager')
		}
	});

})