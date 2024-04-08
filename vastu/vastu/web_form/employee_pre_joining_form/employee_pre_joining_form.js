frappe.ready(function() {
	// bind events here
	$('.web-form-container').css( "width","1000px")
	$('.control-label').css( "font-size","medium")
  	$('.label-area').css( "font-size","medium")


			// frappe.web_form.validate = () => {

			// 	let data = frappe.web_form.get_values();

			// 	var aadhar = validate_aadhar(data)
			// 	if(aadhar == false){
			// 		frappe.msgprint('Enter Valid Aadhar Number');
			// 		return false
			// 	}else{
			// 		var pan = validate_pan(data)
			// 		if(pan == false){
			// 			frappe.msgprint('Enter Valid PAN Number');
			// 			return false
			// 		}
			// 	}
			// };



			// frappe.web_form.on('aadhar_number', (field, value) => {
				
			// 	let data = frappe.web_form.get_values();
			// 	validate_aadhar(data)
			// 	// validate_pan(data)
			// });

})


// function validate_aadhar(data){
// 	var aadharno = /([0-9]){12,12}$/;
// 	if (data.aadhar_number.match(aadharno))

// 		{
// 			console.log(data.aadhar_number)
// 			return true	
// 		}

// 		else{
// 			frappe.throw('Enter Valid Aadhar Number');
// 			return false
		
// 		}
// }

// function validate_pan(data){
// 	var panno = /([a-zA-Z0-9]){10,10}$/;
// 	if (data.pan_card_number.match(panno))
// 	{
// 		console.log(data.pan_card_number)
// 		return true	
// 	}

// 	else{
		
// 		return false
	
// 	}
// }




