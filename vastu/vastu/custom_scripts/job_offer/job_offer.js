frappe.ui.form.on("Job Offer",{
	setup:function(frm){
		console.log('***************')
	},
	custom_state:function(frm){
		if(frm.doc.custom_state){
			if(frm.doc.custom_ctc_per_annum){
				console.log('11111111111111111111')
				salary_calculator(frm)
			}
		}
	},
	custom_ctc_per_annum:function(frm){
		if(frm.doc.custom_state){
			if(frm.doc.custom_ctc_per_annum){
				console.log('11111111111111111111')
				salary_calculator(frm)
			}
		}
	}
});


function salary_calculator(frm){
	console.log(')))))))))))))))))))))))))))')
	frappe.call({
        method: "vastu.vastu.custom_scripts.job_offer.job_offer.salary_calculator",
        args: 
        {
        	custom_ctc_per_annum:frm.doc.custom_ctc_per_annum, 'custom_state':frm.doc.custom_state
        },
        callback: function(r) 
        {
            if(r.message)
            {
            	console.log("r.message==>",r.message)
            	frm.set_value('custom_basic_per_annum',r.message['custom_basic_per_annum'])
            	frm.set_value('custom_hra_per_annum',r.message['custom_hra_per_annum'])
            	frm.set_value('custom_basic',r.message['custom_basic'])
            	frm.set_value('custom_hra',r.message['custom_hra'])
			}
		}
	});
}