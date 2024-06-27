// frappe.ui.form.on('Appointment Letter', {
// 	refresh(frm) {
// 		frm.add_custom_button(__('Send E-Sign'), function(){
// 		}).removeClass("btn-default").addClass("btn-success").css({'color':'white','font-weight': 'bold'});
// 		}
// 	})


frappe.ui.form.on('Appointment Letter', {
	refresh(frm) {
		frm.add_custom_button(__('Send E-Sign'), function(){
			frappe.call({
				method: "vastu.vastu.custom_scripts.appointment_latter.appointment_latter.esign_process",
				args: {
					doc:frm.doc.name, 
				},
				callback: function (r) {
					if(r.message == 1){
							
						frappe.msgprint("Esign Notification Sent to Applicant")
					}else{
						frappe.msgprint("Something Went Wrong !")
					}
				},
			});
		}).removeClass("btn-default").addClass("btn-success").css({'color':'white','font-weight': 'bold'});
		}
	})	
