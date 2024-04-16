
frappe.ui.form.on('Employee Separation', {
	refresh: function(frm) {
	},
	employee: function(frm) {
		// alert("************")
		console.log(frm.doc.employee)
	}
});