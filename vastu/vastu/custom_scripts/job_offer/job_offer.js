frappe.ui.form.on('Job Offer', {
	refresh: function(frm) {
		{
			if (frappe.user.has_role('Employee') && !frappe.user.has_role('HR Manager')){	
				$(".form-assignments").hide();
				$(".form-attachments").hide();
				$(".form-shared").hide();
				$(".form-tags").hide();
				$(".form-sidebar-stats").hide();
				$(".list-unstyled.sidebar-menu.text-muted").hide();
			}
		}
		
	},
});
frappe.ui.form.on("Job Offer", {
    before_workflow_action: function(frm) {
        if (frm.selected_workflow_action === "Send Back") {
            frm.set_df_property('custom_reason_for_send_back', 'reqd', 1);

            if (!frm.doc.custom_reason_for_send_back) {

                // Show initial message
                frappe.msgprint("Please enter reason for sending back.");

                // Show the dialog
                let dialog = new frappe.ui.Dialog({
                    title: "Reason for Sending Back",
                    fields: [
                        {
                            fieldtype: "Small Text",
                            label: "Reason",
                            fieldname: "custom_reason_for_send_back",
                            reqd: 1
                        }
                    ],
                    primary_action_label: "Submit",
                    primary_action(values) {
                        if (!values || !values.custom_reason_for_send_back) {
                            frappe.msgprint("Reason is required.");
                            return;
                        }

                        // Save reason via backend
                        frappe.call({
                            method: "vastu.vastu.custom_scripts.job_offer.job_offer.update_reason",
                            args: {
                                name: frm.doc.name,
                                reason: values.custom_reason_for_send_back
                            },
                            callback: function(r) {
                                dialog.hide();
                                frm.reload_doc();
                            }
                        });
                    }
                });

                dialog.show();

                // Important: prevent workflow action from proceeding
                frappe.validated = false;
            }
        }
    }
});




// frappe.ui.form.on('Job Offer', {
//   before_workflow_action: function(frm) {
//     if (frm.selected_workflow_action === 'Send Back') {
//       frappe.prompt({
//         label: __('Reason for Send Back'),
//         fieldname: 'reason',
//         fieldtype: 'Small Text',
//         reqd: 1
//       }, (values) => {
//         frm.set_value('custom_reason_for_send_back', values.reason);
//         frm.save().then(() => {
//           frm.workflow_action('Send Back');
//         });
//       });
//       return false;
//     }
//   }
// });
cur_frm.fields_dict["custom_entity_details"].get_query = function(doc) {
    return {
        filters: {
            'department': doc.custom_department   
        }
    };
};
frappe.ui.form.on('Job Offer', {
    custom_entity_details: function(frm) {    
        if (!frm.doc.custom_ctc_per_annum) {
            frappe.throw(__('Please enter CTC per annum before selecting Entity.'));
            return;
        } 
        frappe.call({
            method: 'frappe.client.get',
            args: {
                doctype: 'Entity Details',
                name: frm.doc.custom_entity_details
            },
            callback: function(response) {
                if (!response.message) return;

                const entity = response.message;
                const ctc = frm.doc.custom_ctc_per_annum;

                if (ctc <= 1200000) {
                    frm.set_value('custom_l1_entity_approver', entity.l1);
                    frm.set_value('custom_l2_entity_approver', entity.l2);
                    frm.set_value('custom_l3_entity_approver', null);
                } else {
                    frm.set_value('custom_l1_entity_approver', entity.l1_second_stage);
                    frm.set_value('custom_l2_entity_approver', entity.l2_second);
                    frm.set_value('custom_l3_entity_approver', entity.l3);
                }
            }
        });
    }
});




frappe.ui.form.on("Job Offer",{
	// custom_state:function(frm){
	// 	if(frm.doc.custom_state){
	// 		if(frm.doc.custom_ctc_per_annum){
	// 			salary_calculator(frm)
	// 		}
	// 	}
	// },
	custom_ctc_per_annum:function(frm){
		if(frm.doc.custom_state){
			if(frm.doc.custom_ctc_per_annum){
				salary_calculator(frm)
			}
		}
	},
	custom_lunch_allow_per_annum:function(frm){
		if(frm.doc.custom_state){
			if(frm.doc.custom_ctc_per_annum){
				salary_calculator(frm)
			}
		}
	},
	custom_lunch_allow:function(frm){
		if(frm.doc.custom_state){
			if(frm.doc.custom_ctc_per_annum){
				salary_calculator(frm)
			}
		}
	},
	custom_pf_employer_per_annum:function(frm){
		if(frm.doc.custom_state){
			if(frm.doc.custom_ctc_per_annum){
				salary_calculator(frm)
			}
		}
	},
	custom_pf_employer:function(frm){
		if(frm.doc.custom_state){
			if(frm.doc.custom_ctc_per_annum){
				salary_calculator(frm)
			}
		}
	},
	// after_save:function(frm){
	// 	salary_calculator(frm)
	// }
});


function salary_calculator(frm){
	// if(!frm.is_new()){
		frappe.call({
	        method: "vastu.vastu.custom_scripts.job_offer.job_offer.salary_calculator",
	        args: 
	        {
				custom_ctc_per_annum:frm.doc.custom_ctc_per_annum, 
				// 'custom_state':frm.doc.custom_state,
				'name':frm.doc.name
	        },
	        callback: function(r) 
	        {
	            if(r.message)
	            {
	            	console.log("r.message==>",r.message['custom_lta_per_annum'], r.message['custom_lta'])
					
	            	frm.set_value('custom_basic_per_annum',r.message['custom_basic_per_annum'])
					frm.set_value('custom_basic',r.message['custom_basic'])

	            	frm.set_value('custom_hra_per_annum',r.message['custom_hra_per_annum'])
	            	frm.set_value('custom_hra',r.message['custom_hra'])

	            	frm.set_value('custom_state_bonus_per_annum',r.message['custom_state_bonus_per_annum'])
	            	frm.set_value('custom_state_bonus',r.message['custom_state_bonus'])

	            	frm.set_value('custom_gratuity_per_annum',r.message['custom_gratuity_per_annum'])
	            	frm.set_value('custom_gratuity_',r.message['custom_gratuity'])

	            	frm.set_value('custom_other_allowance_fixed_pm_gross', r.message['custom_other_allowance_fixed_pm_gross'])
	            	
					frm.set_value('custom_esic_employer_per_annum',r.message['custom_esic_employer_per_annum'])
	            	frm.set_value('custom_esic_employer',r.message['custom_esic_employer'])

	            	frm.set_value('custom_pf_employer_per_annum',r.message['custom_pf_employer_per_annum'])
	            	frm.set_value('custom_pf_employer',r.message['custom_pf_employer'])

	            	frm.set_value('custom_fixed_ctc_per_annum',r.message['custom_fixed_ctc_per_annum'])
	            	frm.set_value('custom_fixed_ctc',r.message['custom_fixed_ctc'])

	            	frm.set_value('custom_total_ctc',r.message['custom_total_ctc'])
	            	frm.set_value('custom_total_ctc_per_annum',r.message['custom_total_ctc_per_annum'])

	            	frm.set_value('custom_lunch_allow_per_annum',r.message['custom_lunch_allow_per_annum'])
					
	            	frm.set_value('custom_other_allowance',r.message['custom_other_allowance'])
	            	frm.set_value('custom_other_allowance_per_annum',r.message['custom_other_allowance_per_annum'])

	            	frm.set_value('custom_lta_per_annum',r.message['custom_lta_per_annum'])
	            	frm.set_value('custom_lta',r.message['custom_lta'])

	            	
	       			
				}
			}
		});
	// }
}