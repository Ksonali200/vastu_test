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

frappe.ui.form.on('Appraisal Template Goal', 'key_result_area' ,function(frm,  cdt, cdn){
    var row = locals[cdt][cdn];
    var row1 = frappe.model.add_child(cur_frm.doc, "Employee Feedback Rating", "rating_criteria");
    row1.custom_kra_ = row.key_result_area
                        
    refresh_field("rating_criteria");


})