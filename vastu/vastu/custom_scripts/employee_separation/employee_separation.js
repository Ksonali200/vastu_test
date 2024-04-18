
frappe.ui.form.on('Employee Separation', {
	refresh: function(frm) {
	},
	employee: function(frm) {
		// alert("************")
		console.log(frm.doc.employee)
	},


    onload: function(frm, cdt, cdn) {
        frappe.call({
            method: "vastu.vastu.custom_scripts.employee_separation.employee_separation.fetch_task_status",
            args: {
                doc_name:frm.doc.name
            },
            callback: function (r) {
                if (r.message != 0){
                    frm.refresh_field('activities')
                }

            },
        });

    },

    setup: function(frm) {
        // filter employee dropdown as per employee resignation created record
        frm.set_query("employee", function() {
            return {
                query: "vastu.vastu.custom_scripts.employee_separation.employee_separation.filter_employee",
            };
        });

    },  


});