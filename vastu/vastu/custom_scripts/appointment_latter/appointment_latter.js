frappe.ui.form.on('Appointment Letter', {
	refresh(frm) {
		frm.add_custom_button(__('Send E-Sign'), function(){
		}).removeClass("btn-default").addClass("btn-success").css({'color':'white','font-weight': 'bold'});
		}
	})