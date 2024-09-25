// frappe.ui.form.on('BGV', {
// 	refresh: function(frm) {
// 		{
// 			if (frappe.user.has_role('Employee')){	
// 				$(".form-assignments").hide();
// 				$(".form-attachments").hide();
// 				$(".form-shared").hide();
// 				$(".form-tags").hide();
// 				$(".form-sidebar-stats").hide();
// 				$(".list-unstyled.sidebar-menu.text-muted").hide();
// 			}
// 		}
		
// 	},
// });	

frappe.ui.form.on('BGV', {
	refresh: function(frm) {
        
		if(frm.doc.aadhar_verification_status =="Cleared" ){
			frm.set_value("aadhar", frm.doc.aadhar_verification_status);
			change_field_color("#00FF00")
		} 
		else if(frm.doc.aadhar_verification_status =="Minor Discrepancy"){
			frm.set_value("aadhar", 'Major');
			change_field_color("#FFFF00")
		}
		else if(frm.doc.aadhar_verification_status =="Major Discrepancy"){
			frm.set_value("aadhar",'Minor');
			change_field_color("#FF0000")
		}

		if(frm.doc.education_verification_status == 'Cleared' ){
			frm.set_value("education", frm.doc.education_verification_status);
			education_change_field_color("#00FF00")
		}
		else if(frm.doc.education_verification_status == 'Minor Discrepancy'){
			frm.set_value("education", 'Minor');
			education_change_field_color("#FFFF00")
		}
		else if(frm.doc.education_verification_status == 'Major Discrepancy'){
			frm.set_value("education", 'Major');
			education_change_field_color("#FF0000")	
		}

		if(frm.doc.reference_verification_status == 'Cleared' ){
			frm.set_value("ref", frm.doc.reference_verification_status);
			ref_change_field_color("#00FF00")
		}
		else if(frm.doc.reference_verification_status == 'Minor Discrepancy'){
			frm.set_value("ref", 'Minor');
			ref_change_field_color("#FFFF00")
		}
		else if(frm.doc.reference_verification_status == 'Major Discrepancy'){
			frm.set_value("ref", 'Major');
			ref_change_field_color("#FF0000")	
		}

		if(frm.doc.employment_verification == 'Cleared'){
			frm.set_value("employment", frm.doc.employment_verification);
			emp_change_field_color("#00FF00")
		}
		else if(frm.doc.employment_verification == 'Minor Discrepancy'){
			frm.set_value("employment", 'Minor');
			emp_change_field_color("#FFFF00")
		}
		else if(frm.doc.employment_verification == 'Major Discrepancy'){
			frm.set_value("employment", 'Major');
			emp_change_field_color("#FF0000")	
		}

		if(frm.doc.relieving_letter_auth == 'Cleared'){
			frm.set_value("relieving", frm.doc.relieving_letter_auth);
			rel_change_field_color("#00FF00")
		}
		else if(frm.doc.relieving_letter_auth == 'Minor Discrepancy'){
			frm.set_value("relieving", 'Minor');
			rel_change_field_color("#FFFF00")
		}
		else if(frm.doc.relieving_letter_auth == 'Major Discrepancy'){
			frm.set_value("relieving", 'Major');
			rel_change_field_color("#FF0000")	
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
		if(frm.doc.aadhar_verification_status =="Cleared" ){
			change_field_color("#00FF00")
		} 
		else if(frm.doc.aadhar_verification_status =="Minor Discrepancy"){
			change_field_color("#FFFF00")
		}
		else if(frm.doc.aadhar_verification_status =="Major Discrepancy"){
			change_field_color("#FF0000")
		}

		if(frm.doc.education_verification_status == 'Cleared' ){
			education_change_field_color("#00FF00")
		}
		else if(frm.doc.education_verification_status == 'Minor Discrepancy'){
			education_change_field_color("#FFFF00")
		}
		else if(frm.doc.education_verification_status == 'Major Discrepancy'){
			education_change_field_color("#FF0000")	
		}

		if(frm.doc.reference_verification_status == 'Cleared' ){
			ref_change_field_color("#00FF00")
		}
		else if(frm.doc.reference_verification_status == 'Minor Discrepancy'){
			ref_change_field_color("#FFFF00")
		}
		else if(frm.doc.reference_verification_status == 'Major Discrepancy'){
			ref_change_field_color("#FF0000")	
		}

		if(frm.doc.employment_verification == 'Cleared'){
			emp_change_field_color("#00FF00")
		}
		else if(frm.doc.employment_verification == 'Minor Discrepancy'){
			emp_change_field_color("#FFFF00")
		}
		else if(frm.doc.employment_verification == 'Major Discrepancy'){
			emp_change_field_color("#FF0000")	
		}

		if(frm.doc.relieving_letter_auth == 'Cleared'){
			rel_change_field_color("#00FF00")
		}
		else if(frm.doc.relieving_letter_auth == 'Minor Discrepancy'){
			rel_change_field_color("#FFFF00")
		}
		else if(frm.doc.relieving_letter_auth == 'Major Discrepancy'){
			rel_change_field_color("#FF0000")	
		}
	},
	on_submit: function(frm) {
        
		if(frm.doc.aadhar_verification_status =="Cleared" ){
			frm.set_value("aadhar", frm.doc.aadhar_verification_status);
			change_field_color("#00FF00")
		} 
		else if(frm.doc.aadhar_verification_status =="Minor Discrepancy"){
			frm.set_value("aadhar", 'Major');
			change_field_color("#FFFF00")
		}
		else if(frm.doc.aadhar_verification_status =="Major Discrepancy"){
			frm.set_value("aadhar",'Minor');
			change_field_color("#FF0000")
		}

		if(frm.doc.education_verification_status == 'Cleared' ){
			frm.set_value("education", frm.doc.education_verification_status);
			education_change_field_color("#00FF00")
		}
		else if(frm.doc.education_verification_status == 'Minor Discrepancy'){
			frm.set_value("education", 'Minor');
			education_change_field_color("#FFFF00")
		}
		else if(frm.doc.education_verification_status == 'Major Discrepancy'){
			frm.set_value("education", 'Major');
			education_change_field_color("#FF0000")	
		}

		if(frm.doc.reference_verification_status == 'Cleared' ){
			frm.set_value("ref", frm.doc.reference_verification_status);
			ref_change_field_color("#00FF00")
		}
		else if(frm.doc.reference_verification_status == 'Minor Discrepancy'){
			frm.set_value("ref", 'Minor');
			ref_change_field_color("#FFFF00")
		}
		else if(frm.doc.reference_verification_status == 'Major Discrepancy'){
			frm.set_value("ref", 'Major');
			ref_change_field_color("#FF0000")	
		}

		if(frm.doc.employment_verification == 'Cleared'){
			frm.set_value("employment", frm.doc.employment_verification);
			emp_change_field_color("#00FF00")
		}
		else if(frm.doc.employment_verification == 'Minor Discrepancy'){
			frm.set_value("employment", 'Minor');
			emp_change_field_color("#FFFF00")
		}
		else if(frm.doc.employment_verification == 'Major Discrepancy'){
			frm.set_value("employment", 'Major');
			emp_change_field_color("#FF0000")	
		}

		if(frm.doc.relieving_letter_auth == 'Cleared'){
			frm.set_value("relieving", frm.doc.relieving_letter_auth);
			rel_change_field_color("#00FF00")
		}
		else if(frm.doc.relieving_letter_auth == 'Minor Discrepancy'){
			frm.set_value("relieving", 'Minor');
			rel_change_field_color("#FFFF00")
		}
		else if(frm.doc.relieving_letter_auth == 'Major Discrepancy'){
			frm.set_value("relieving", 'Major');
			rel_change_field_color("#FF0000")	
		}

		frm.fields_dict['aadhar_authentication'].grid.wrapper.on('grid-row-render', function(e, grid_row) {
            if (!grid_row.doc.employee) {
                grid_row.doc.employee = frm.doc.employee;
            }
        });
	},
	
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


