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