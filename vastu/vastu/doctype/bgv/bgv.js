// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('BGV', {
	refresh: function(frm) {
		console.log('11')
		if(frm.doc.aadhar_verification_status =="Cleared" ){
			change_field_color("#11e832b5")
		} 
		else if(frm.doc.aadhar_verification_status =="Minor Discrepancy"){
			change_field_color("#fff68f")
		}
		else if(frm.doc.aadhar_verification_status =="Major Discrepancy"){
			change_field_color("#dd5d5d")
		}

		if(frm.doc.education_verification_status == 'Cleared' ){
			education_change_field_color("#11e832b5")
		}
		else if(frm.doc.education_verification_status == 'Minor Discrepancy'){
			education_change_field_color("#fff68f")
		}
		else if(frm.doc.education_verification_status == 'Major Discrepancy'){
			education_change_field_color("#fff68f")	
		}

		if(frm.doc.reference_verification_status == 'Cleared' ){
			ref_change_field_color("#11e832b5")
		}
		else if(frm.doc.reference_verification_status == 'Minor Discrepancy'){
			ref_change_field_color("#fff68f")
		}
		else if(frm.doc.reference_verification_status == 'Major Discrepancy'){
			ref_change_field_color("#fff68f")	
		}

		if(frm.doc.employment_verification == 'Cleared'){
			emp_change_field_color("#11e832b5")
		}
		else if(frm.doc.employment_verification == 'Minor Discrepancy'){
			emp_change_field_color("#fff68f")
		}
		else if(frm.doc.employment_verification == 'Major Discrepancy'){
			emp_change_field_color("#fff68f")	
		}

		if(frm.doc.relieving_letter_auth == 'Cleared'){
			rel_change_field_color("#11e832b5")
		}
		else if(frm.doc.relieving_letter_auth == 'Minor Discrepancy'){
			rel_change_field_color("#fff68f")
		}
		else if(frm.doc.relieving_letter_auth == 'Major Discrepancy'){
			rel_change_field_color("#fff68f")	
		}

		frm.fields_dict['aadhar_authentication'].grid.wrapper.on('grid-row-render', function(e, grid_row) {
            if (!grid_row.doc.employee) {
                grid_row.doc.employee = frm.doc.employee;
            }
        });
	},
	employee: function(frm) {
        $.each(frm.doc.aadhar_authentication || [], function(i, d) {
            d.employee = frm.doc.employee;
        });
        frm.refresh_field('aadhar_authentication');

        $.each(frm.doc.education_verification || [], function(i, d) {
            d.employee = frm.doc.employee;
        });
        frm.refresh_field('education_verification');

        $.each(frm.doc.reference_checks || [], function(i, d) {
            d.employee = frm.doc.employee;
        });
        frm.refresh_field('reference_checks');

        $.each(frm.doc.employment_verification_table || [], function(i, d) {
            d.employee = frm.doc.employee;
        });
        frm.refresh_field('employment_verification_table');
    },
	setup:function(frm){
		console.log('222222222')
		if(frm.doc.aadhar_verification_status =="Cleared" ){
			change_field_color("#11e832b5")
		} 
		else if(frm.doc.aadhar_verification_status =="Minor Discrepancy"){
			change_field_color("#fff68f")
		}
		else if(frm.doc.aadhar_verification_status =="Major Discrepancy"){
			change_field_color("#dd5d5d")
		}

		if(frm.doc.education_verification_status == 'Cleared' ){
			education_change_field_color("#11e832b5")
		}
		else if(frm.doc.education_verification_status == 'Minor Discrepancy'){
			education_change_field_color("#fff68f")
		}
		else if(frm.doc.education_verification_status == 'Major Discrepancy'){
			education_change_field_color("#fff68f")	
		}

		if(frm.doc.reference_verification_status == 'Cleared' ){
			ref_change_field_color("#11e832b5")
		}
		else if(frm.doc.reference_verification_status == 'Minor Discrepancy'){
			ref_change_field_color("#fff68f")
		}
		else if(frm.doc.reference_verification_status == 'Major Discrepancy'){
			ref_change_field_color("#fff68f")	
		}

		if(frm.doc.employment_verification == 'Cleared'){
			emp_change_field_color("#11e832b5")
		}
		else if(frm.doc.employment_verification == 'Minor Discrepancy'){
			emp_change_field_color("#fff68f")
		}
		else if(frm.doc.employment_verification == 'Major Discrepancy'){
			emp_change_field_color("#fff68f")	
		}

		if(frm.doc.relieving_letter_auth == 'Cleared'){
			rel_change_field_color("#11e832b5")
		}
		else if(frm.doc.relieving_letter_auth == 'Minor Discrepancy'){
			rel_change_field_color("#fff68f")
		}
		else if(frm.doc.relieving_letter_auth == 'Major Discrepancy'){
			rel_change_field_color("#fff68f")	
		}
	}
	
	
});

let change_field_color = function(color){
	$('select[data-fieldname="aadhar_verification_status"]').css("background-color", color)
}

let education_change_field_color = function(color){
	$('select[data-fieldname="education_verification_status"]').css("background-color", color)
}

let ref_change_field_color = function(color){
	$('select[data-fieldname="reference_verification_status"]').css("background-color", color)

}	


let emp_change_field_color = function(color){
	$('select[data-fieldname="employment_verification"]').css("background-color", color)

}


let rel_change_field_color = function(color) {
	$('select[data-fieldname="relieving_letter_auth"]').css("background-color", color)
}