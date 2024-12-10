
frappe.ui.form.on('Appraisal', {
	refresh: function(frm) {
        if(frm.doc.custom_user_id == frappe.session.user){
		    cur_frm.fields_dict['custom_questionnaires'].grid.wrapper.find('.grid-add-row').hide();
        }
		if(frm.doc.custom_l1_manager == frappe.session.user){
		    cur_frm.fields_dict['custom_questionnaires'].grid.wrapper.find('.grid-add-row').hide();
        }
		if(frm.doc.custom_l2_manager == frappe.session.user){
		    cur_frm.fields_dict['custom_questionnaires'].grid.wrapper.find('.grid-add-row').hide();
        } 
		if(frm.doc.custom_functional_head == frappe.session.user){
		    cur_frm.fields_dict['custom_questionnaires'].grid.wrapper.find('.grid-add-row').hide();
        } 
        
        if(frm.doc.custom_user_id == frappe.session.user){
		    frm.set_df_property("appraisal_template", "hidden", 1);
		    frm.set_df_property("rate_goals_manually", "hidden", 1);
		    frm.set_df_property("section_break_kras", "hidden", 1);

		    frm.set_df_property("section_break_goals", "hidden", 1);
		    frm.set_df_property("total_section", "hidden", 1);

		    frm.set_df_property("final_score", "hidden", 1);
		    frm.set_df_property("feedback_html", "hidden", 1);
		    frm.set_df_property("section_break_20", "hidden", 1);

		    frm.set_df_property("custom_competency_assessment2", "hidden", 1);
		    frm.set_df_property("custom_competency_assessment1", "hidden", 1);
        } 
        
    },
})       

// frappe.ui.form.on("Appraisal", {
// 	setup: function (frm) {
// 		alert("okkkkkkkk")
// 		frm.setup_chart = function () {
// 			alert("ppppppp")
// 			if(frm.doc.custom_user_id == frappe.session.user){
// 				console.log(".................",frm.doc.custom_user_id)
// 				const labels = [];
// 				const maximum_scores = [];
// 				const scores = [];
	
// 				frm.doc.appraisal_kra.forEach((d) => {
// 					labels.push(d.kra);
// 					maximum_scores.push(d.per_weightage || 0);
// 					scores.push(d.goal_score || 0);
// 				});
	
// 				if (labels.length && maximum_scores.length && scores.length) {
// 					frm.dashboard.render_graph({
// 						data: {
// 							labels: labels,
// 							datasets: [
// 								{
// 									name: "Maximum Score",
// 									chartType: "bar",
// 									values: maximum_scores,
// 								},
// 								{
// 									name: "Score Obtained",
// 									chartType: "bar",
// 									values: scores,
// 								},
// 							],
// 						},
// 						title: __("Scores"),
// 						height: 250,
// 						type: "bar",
// 						barOptions: {
// 							spaceRatio: 0.7,
// 						},
// 						colors: ["blue", "green"],
// 					});
// 					// console.log(".........1",frm.dashboard)
// 				}
// 			}
// 		}

// 	},
	
       
// });

