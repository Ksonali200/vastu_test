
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

frappe.ui.form.on("Appraisal", {
	refresh(frm) {
		if (!frm.doc.__islocal) {
			frm.trigger("add_custom_buttons");
			frm.trigger("show_feedback_history");
			frm.trigger("setup_chart");
		}

		// don't allow removing image (fetched from employee)
		frm.sidebar.image_wrapper.find(".sidebar-image-actions").addClass("hide");
	},

	appraisal_template(frm) {
		if (frm.doc.appraisal_template) {
			frm.call("set_kras_and_rating_criteria", () => {
				frm.refresh_field("appraisal_kra");
				frm.refresh_field("feedback_ratings");
			});
		}
	},

	appraisal_cycle(frm) {
		if (frm.doc.appraisal_cycle) {
			frappe.run_serially([
				() => {
					if (frm.doc.__islocal && frm.doc.appraisal_cycle) {
						frappe.db.get_value(
							"Appraisal Cycle",
							frm.doc.appraisal_cycle,
							"kra_evaluation_method",
							(r) => {
								if (r.kra_evaluation_method) {
									frm.set_value(
										"rate_goals_manually",
										cint(r.kra_evaluation_method === "Manual Rating"),
									);
								}
							},
						);
					}
				},
				() => {
					frm.call({
						method: "set_appraisal_template",
						doc: frm.doc,
					});
				},
			]);
		}
	},

	add_custom_buttons(frm) {
		frm.add_custom_button(__("View Goals"), function () {
			frappe.route_options = {
				company: frm.doc.company,
				employee: frm.doc.employee,
				appraisal_cycle: frm.doc.appraisal_cycle,
			};
			frappe.set_route("Tree", "Goal");
		});
	},

	show_feedback_history(frm) {
		frappe.require("performance.bundle.js", () => {
			const feedback_history = new hrms.PerformanceFeedback({
				frm: frm,
				wrapper: $(frm.fields_dict.feedback_html.wrapper),
			});
			feedback_history.refresh();
		});
	},

	setup_chart(frm) {
        if(frm.doc.custom_user_id == frappe.session.user){
            const labels = [];
            const maximum_scores = [];
            const scores = [];

            frm.doc.appraisal_kra.forEach((d) => {
                labels.push(d.kra);
                maximum_scores.push(d.per_weightage || 0);
                scores.push(d.goal_score || 0);
            });

            if (labels.length && maximum_scores.length && scores.length) {
                frm.dashboard.render_graph({
                    data: {
                        labels: labels,
                        datasets: [
                            {
                                name: "Maximum Score",
                                chartType: "bar",
                                values: maximum_scores,
                            },
                            {
                                name: "Score Obtained",
                                chartType: "bar",
                                values: scores,
                            },
                        ],
                    },
                    title: __("Scores"),
                    height: 250,
                    type: "bar",
                    barOptions: {
                        spaceRatio: 0.7,
                    },
                    colors: ["blue", "green"],
                });
                console.log(".........1",frm.dashboard)
            }
        }
    },
        

	calculate_total(frm) {
		let total = 0;

		frm.doc.goals.forEach((d) => {
			total += flt(d.score_earned);
		});

		frm.set_value("total_score", total);
	},
});




