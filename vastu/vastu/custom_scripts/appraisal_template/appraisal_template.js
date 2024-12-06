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




// frappe.ui.form.on('Appraisal Template Goal', {
//     refresh: function (frm, cdt, cdn) {
//         frm.fields_dict['goals'].grid.delete_rows = function (frm, cdt, cdn) {
//            console.log("----------------------")
//             handle_child_row_delete(frm, 'goals', 'rating_criteria', cdt, cdn);
//         };
//     }
// });

// function handle_child_row_delete(frm, source_table, target_table, cdt, cdn) {
//     const deleted_row = frappe.get_doc(cdt, cdn); 
//     console.log(deleted_row)
//     const common_field_value = deleted_row.key_result_area; // Replace with your actual common field name

//     if (!common_field_value) {
//         return;
//     }

//     const target_table_rows = frm.doc[target_table] || [];
//     const matching_row_index = target_table_rows.findIndex(row => row.custom_kra_ === common_field_value);

//     if (matching_row_index > -1) {
//         frm.get_field(target_table).grid.grid_rows[matching_row_index].remove();
//         frm.refresh_field(target_table);
//     }
// }