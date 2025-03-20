
frappe.ui.form.on('Appraisal', {
	
	appraisal_cycle: function(frm){
		if(frm.doc.appraisal_cycle){
			if(frm.doc.custom_ho == 1){
				frm.set_df_property("appraisal_template", "hidden", 0);
				frm.set_df_property("rate_goals_manually", "hidden", 0);
				frm.set_df_property("section_break_kras", "hidden", 0);
				frm.set_df_property("section_break_goals", "hidden", 0);
				frm.set_df_property("total_section", "hidden", 0);
				frm.set_df_property("custom_questionnaire1", "hidden", 0);
	
			}
			if(frm.doc.custom_ho == 0){
				frm.set_df_property("custom_questionnaire1", "hidden", 1);
			}
		}
	},

	refresh: function(frm) {
		frm.refresh_field('self_ratings');

		if(frm.doc.custom_ho == 1){
			frm.set_df_property("appraisal_template", "hidden", 0);
			frm.set_df_property("rate_goals_manually", "hidden", 0);
			frm.set_df_property("section_break_kras", "hidden", 0);
			frm.set_df_property("section_break_goals", "hidden", 0);
			frm.set_df_property("total_section", "hidden", 0);

			frm.set_df_property("custom_questionnaire1", "hidden", 0);

		}
		if(frm.doc.custom_ho == 0){
			frm.set_df_property("custom_questionnaire1", "hidden", 1);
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

		    frm.set_df_property("custom_rating_by_l1_manager", "hidden", 1);
		    frm.set_df_property("custom_rating_by_l2_manager", "hidden", 1);
		    frm.set_df_property("custom_rating_by_function_head", "hidden", 1);
		    frm.set_df_property("custom_competency_assessment1", "hidden", 1);
		    frm.set_df_property("custom_promotion_recommend", "hidden", 1);
			frm.set_df_property("custom_feedback_by_l1_manager", "hidden", 1);
			frm.set_df_property("custom_feedback_by_l2_manager", "hidden", 1);
		    frm.set_df_property("custom_feedback_by_function_head", "hidden", 1);
        }
		
		

		if(frm.doc.custom_l1_manager == frappe.session.user && frm.doc.workflow_state == 'Pending With L1'){
			frm.set_df_property("custom_rating_by_l2_manager", "hidden", 1);
		    frm.set_df_property("custom_rating_by_function_head", "hidden", 1);
		    frm.set_df_property("custom_promotion_recommend", "hidden", 1);
		    frm.set_df_property("custom_feedback_by_l2_manager", "read_only", 1);
		    frm.set_df_property("custom_feedback_by_function_head", "read_only", 1);
		    frm.set_df_property("final_score", "read_only", 1);
		    frm.set_df_property("appraisal_template", "read_only", 1);
		}

		if(frm.doc.custom_l2_manager == frappe.session.user && frm.doc.workflow_state == 'Pending With L2'){
		    frm.set_df_property("custom_rating_by_l1_manager", "read_only", 1);
		    frm.set_df_property("custom_rating_by_function_head", "hidden", 1);
		    frm.set_df_property("custom_promotion_recommend", "hidden", 1);
			frm.set_df_property("custom_feedback_by_l1_manager", "read_only", 1);
			frm.set_df_property("custom_feedback_by_function_head", "read_only", 1);
			frm.set_df_property("final_score", "read_only", 1);
			frm.set_df_property("appraisal_template", "read_only", 1);

		}

		if(frm.doc.custom_functional_head == frappe.session.user && frm.doc.workflow_state == 'Pending With Functional Head'){
		    frm.set_df_property("custom_rating_by_function_head", "read_only", 0);
		    frm.set_df_property("custom_rating_by_l1_manager", "read_only", 1);
		    frm.set_df_property("custom_rating_by_l2_manager", "read_only", 1);
		    frm.set_df_property("custom_promotion_recommend", "hidden", 1);
			frm.set_df_property("custom_feedback_by_l1_manager", "read_only", 1);
			frm.set_df_property("custom_feedback_by_l2_manager", "read_only", 1);
			frm.set_df_property("final_score", "read_only", 1);
			frm.set_df_property("appraisal_template", "read_only", 1);

			
		}

		if(frm.doc.custom_user_id == frappe.session.user){
			cur_frm.fields_dict['custom_questionnaire1'].grid.wrapper.find('.grid-add-row').hide();
			cur_frm.fields_dict['self_ratings'].grid.wrapper.find('.grid-add-row').hide();
			cur_frm.fields_dict['custom_competency_assessment1'].grid.wrapper.find('.grid-add-row').hide();
		}
		if(frm.doc.custom_l1_manager == frappe.session.user && frm.doc.workflow_state == 'Pending With L1'){
		    cur_frm.fields_dict['custom_questionnaire1'].grid.wrapper.find('.grid-add-row').hide();
			cur_frm.fields_dict['self_ratings'].grid.wrapper.find('.grid-add-row').hide();
			cur_frm.fields_dict['appraisal_kra'].grid.wrapper.find('.grid-add-row').hide();
			cur_frm.fields_dict['custom_competency_assessment1'].grid.wrapper.find('.grid-add-row').hide();
        }
		if(frm.doc.custom_l2_manager == frappe.session.user && frm.doc.workflow_state == 'Pending With L2'){
		    cur_frm.fields_dict['custom_questionnaire1'].grid.wrapper.find('.grid-add-row').hide();
			cur_frm.fields_dict['self_ratings'].grid.wrapper.find('.grid-add-row').hide();
			cur_frm.fields_dict['appraisal_kra'].grid.wrapper.find('.grid-add-row').hide();
			cur_frm.fields_dict['custom_competency_assessment1'].grid.wrapper.find('.grid-add-row').hide();
        } 
		if(frm.doc.custom_functional_head == frappe.session.user && frm.doc.workflow_state == 'Pending With Functional Head'){
		    cur_frm.fields_dict['custom_questionnaire1'].grid.wrapper.find('.grid-add-row').hide();
			cur_frm.fields_dict['self_ratings'].grid.wrapper.find('.grid-add-row').hide();
			cur_frm.fields_dict['appraisal_kra'].grid.wrapper.find('.grid-add-row').hide();
			cur_frm.fields_dict['custom_competency_assessment1'].grid.wrapper.find('.grid-add-row').hide();
        } 

		
        
    },
})       


frappe.ui.form.on("Employee Feedback Rating", "custom_rating", function (frm, cdt, cdn) {
    var row = locals[cdt][cdn];
    if (row.custom_rating > 5 || row.custom_rating < 1){
		frappe.throw("Rating by <b>Employee</b> must up to 5, Currently it is "+ row.custom_rating)
	}
});

frappe.ui.form.on("Employee Feedback Rating", "custom_l1_manager", function (frm, cdt, cdn) {
    var row = locals[cdt][cdn];
    if (row.custom_l1_manager > 5 || row.custom_l1_manager < 1){
		frappe.throw("Rating by <b>L1 Manager</b> must up to 5, Currently it is "+ row.custom_l1_manager)
	}
});



frappe.ui.form.on('Appraisal', {
    onload: function(frm) {
		if(frm.doc.custom_user_id == frappe.session.user){
			frm.fields_dict['self_ratings'].grid.get_data().forEach(row => {
				frappe.meta.get_docfield(
					'Employee Feedback Rating', 
					'custom_kra_', 
					frm.doc.name
				).read_only = true;

				frappe.meta.get_docfield(
					'Employee Feedback Rating', 
					'criteria', 
					frm.doc.name
				).read_only = true;

				frappe.meta.get_docfield(
					'Employee Feedback Rating', 
					'per_weightage', 
					frm.doc.name
				).read_only = true;
				
				frappe.meta.get_docfield(
					'Employee Feedback Rating', 
					'custom_l1_manager',
					frm.doc.name
				).read_only = true;
			});
		   
			frm.refresh_field('self_ratings');
		}
		
		if(frm.doc.custom_l1_manager == frappe.session.user && frm.doc.workflow_state == 'Pending With L1'){
			frm.fields_dict['self_ratings'].grid.get_data().forEach(row => {
				frappe.meta.get_docfield(
					'Employee Feedback Rating', 
					'custom_rating', 
					frm.doc.name
				).read_only = true;

				frappe.meta.get_docfield(
					'Employee Feedback Rating', 
					'custom_feedback_by_employee', 
					frm.doc.name
				).read_only = true;
			});
		   
			frm.refresh_field('self_ratings');

			// frm.fields_dict['custom_competency_assessment1'].grid.get_data().forEach(row => {
			// 	frappe.meta.get_docfield(
			// 		'Competency Assessment', 
			// 		'remark_by_l2_manager', 
			// 		frm.doc.name
			// 	).read_only = true;

			// 	frappe.meta.get_docfield(
			// 		'Competency Assessment', 
			// 		'remark_by_functional_head', 
			// 		frm.doc.name
			// 	).read_only = true;
			// });
		   
			// frm.refresh_field('custom_competency_assessment1');
		}

		if(frm.doc.custom_l2_manager == frappe.session.user && frm.doc.workflow_state == 'Pending With L2'){
			frm.fields_dict['self_ratings'].grid.get_data().forEach(row => {
				frappe.meta.get_docfield(
					'Employee Feedback Rating', 
					'custom_rating',
					frm.doc.name
				).read_only = true;

				frappe.meta.get_docfield(
					'Employee Feedback Rating', 
					'custom_l1_manager',
					frm.doc.name
				).read_only = true;

				frappe.meta.get_docfield(
					'Employee Feedback Rating', 
					'custom_feedback_by_employee', 
					frm.doc.name
				).read_only = true;
			});
		   
			frm.refresh_field('self_ratings');

			frm.fields_dict['custom_competency_assessment1'].grid.get_data().forEach(row => {
				frappe.meta.get_docfield(
					'Competency Assessment', 
					'remark_by_l1_manager',
					frm.doc.name
				).read_only = true;

				frappe.meta.get_docfield(
					'Competency Assessment', 
					'remark_by_functional_head',
					frm.doc.name
				).read_only = true;

				frappe.meta.get_docfield(
					'Competency Assessment', 
					'appraiser_rating',
					frm.doc.name
				).read_only = true;
			});
			frm.refresh_field('custom_competency_assessment1');
		}

		if(frm.doc.custom_functional_head == frappe.session.user && frm.doc.workflow_state == 'Pending With Functional Head'){
			frm.fields_dict['self_ratings'].grid.get_data().forEach(row => {
				frappe.meta.get_docfield(
					'Employee Feedback Rating', 
					'custom_rating',
					frm.doc.name
				).read_only = true;

				frappe.meta.get_docfield(
					'Employee Feedback Rating', 
					'custom_l1_manager',
					frm.doc.name
				).read_only = true;

				frappe.meta.get_docfield(
					'Employee Feedback Rating', 
					'custom_feedback_by_employee', 
					frm.doc.name
				).read_only = true;
			});
		   
			frm.refresh_field('self_ratings');

			frm.fields_dict['self_ratings'].grid.get_data().forEach(row => {
				frappe.meta.get_docfield(
					'Competency Assessment', 
					'remark_by_l1_manager',
					frm.doc.name
				).read_only = true;

				frappe.meta.get_docfield(
					'Competency Assessment', 
					'remark_by_l2_manager',
					frm.doc.name
				).read_only = true;

				frappe.meta.get_docfield(
					'Competency Assessment', 
					'appraiser_rating',
					frm.doc.name
				).read_only = true;
			});
		   
			frm.refresh_field('custom_competency_assessment1');
		}

		

		// if(frm.doc.custom_l2_manager == frappe.session.user){
		// 	frm.fields_dict['custom_competency_assessment1'].grid.get_data().forEach(row => {
		// 		frappe.meta.get_docfield(
		// 			'Competency Assessment', 
		// 			'remark_by_l1_manager',
		// 			frm.doc.name
		// 		).read_only = true;

		// 		frappe.meta.get_docfield(
		// 			'Competency Assessment', 
		// 			'remark_by_functional_head',
		// 			frm.doc.name
		// 		).read_only = true;

		// 		frappe.meta.get_docfield(
		// 			'Competency Assessment', 
		// 			'appraiser_rating',
		// 			frm.doc.name
		// 		).read_only = true;
		// 	});
		// 	frm.refresh_field('custom_competency_assessment1');
		// }

		// if(frm.doc.custom_functional_head == frappe.session.user){
		// 	frm.fields_dict['self_ratings'].grid.get_data().forEach(row => {
		// 		frappe.meta.get_docfield(
		// 			'Competency Assessment', 
		// 			'remark_by_l1_manager',
		// 			frm.doc.name
		// 		).read_only = true;

		// 		frappe.meta.get_docfield(
		// 			'Competency Assessment', 
		// 			'remark_by_l2_manager',
		// 			frm.doc.name
		// 		).read_only = true;

		// 		frappe.meta.get_docfield(
		// 			'Competency Assessment', 
		// 			'appraiser_rating',
		// 			frm.doc.name
		// 		).read_only = true;
		// 	});
		   
		// 	frm.refresh_field('custom_competency_assessment1');
		// }
		
    }
});




cur_frm.fields_dict["employee"].get_query = function(doc){
	return {
		query:"vastu.vastu.custom_scripts.appraisal.appraisal.get_employee_filtration",
		filters: {
			'appraisal_cycle': doc.appraisal_cycle,
		}
	}
}