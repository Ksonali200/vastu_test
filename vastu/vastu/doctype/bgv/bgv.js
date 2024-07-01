// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('BGV', {
	refresh: function(frm) {
		/*color_code_aadhar(frm)*/
		console.log('11')
		/*frm.set_df_property('aadhar_verification_status','Select','Data', 'background-color','#29CD42');*/
		//$('input[data-fieldname="aadhar_verification_status"]').css("color","red")
		change_field_color("#FFE4C4") 
	},
	change_field_color:function(color){
		alert('success')
		frappe.meta.get_fieldnames(cur_frm.doctype, cur_frm.aadhar_verification_status).forEach(field => {
	        $('input[data-fieldname="'+field+'"]').css("background-color", color)
	        $('select[data-fieldname="'+field+'"]').css("background-color", color)
	        $('textarea[data-fieldname="'+field+'"]').css("background-color", color)
	    });
	    $('.like-disabled-input').css("background-color", color)

	},
	aadhar_verification_status:function(frm){
		color_code_aadhar(frm)
	}
});


function color_code_aadhar(frm){
	alert('success')
	if(frm.doc.aadhar_verification_status == 'Cleared'){
		frm.set_value('custom_aadhar_color_code', '#29CD42')
		frm.set_df_property('aadhar_verification_status','Select','Data', 'background-color','#29CD42');
	}
	else if(frm.doc.aadhar_verification_status == 'Major Discrepancy'){
		frm.set_value('custom_aadhar_color_code', '#29CD42')
	}
}