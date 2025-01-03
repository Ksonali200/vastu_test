frappe.ui.form.on('Appraisal Template', {
	
    refresh: function(frm) {
		// cur_frm.fields_dict['rating_criteria'].grid.wrapper.find('.grid-add-row').hide();
        // frm.get_field('rating_criteria').grid.cannot_add_rows = true;

    },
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

frappe.ui.form.on('Appraisal Template Goal', {
    before_goals_remove: function(frm, cdt, cdn){
        let row = locals[cdt][cdn];
        handle_child_row_delete(frm, 'goals', 'rating_criteria', row.key_result_area);
    }
});

function handle_child_row_delete(frm, source_table, target_table, child) {
    const target_table_rows = frm.doc[target_table] || [];
    target_table_rows.forEach(row => {
        if (row.custom_kra_ == child) {
            var matching_row_index = target_table_rows.findIndex(row => row.custom_kra_ === child);
            frm.get_field(target_table).grid.grid_rows[matching_row_index].remove();
            frm.refresh_field(target_table);
        }})
   
}