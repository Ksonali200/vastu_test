// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('BGV', {
	refresh: function(frm) {
		console.log('11')
		if(frm.doc.aadhar_verification_status =="Cleared"){
			change_field_color("#11e832b5")
		} 
		else if(frm.doc.aadhar_verification_status =="Minor Discrepancy"){
			change_field_color("#fff68f")
		}
		else if(frm.doc.aadhar_verification_status =="Major Discrepancy"){
			change_field_color("#dd5d5d")
		}
		// else{
		// 	change_field_color("#000080")
		// }
	},
	
	
});

let change_field_color = function(color){
		$('select[data-fieldname="aadhar_verification_status"]').css("background-color", color)
}

