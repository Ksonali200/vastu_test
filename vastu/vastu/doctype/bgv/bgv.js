// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt

frappe.ui.form.on('BGV', {
	refresh: function(frm) {
		console.log('********11***************')
	}
});


frappe.ui.form.on('Executive Summary',{
	select_components_verified:function(frm){
		alert('2222')
	}
});
