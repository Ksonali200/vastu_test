frappe.ui.form.on('Appraisal Template', {
	
    setup: function (frm, cdt, cdn) {
        frm.fields_dict['rating_criteria'].grid.get_field('criteria').get_query = function (frm, cdt, cdn) {
            var row = locals[cdt][cdn];
            return {
                query: "vastu.vastu.custom_scripts.appraisal_template.appraisal_template.get_filters",
                filters: {
                    'kra': row.custom_kra_
                }
            };    
        }
},

})       
