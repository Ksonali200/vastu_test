frappe.ui.form.on('Exit Interview', {
	refresh: function(frm) {
		{
			if (frappe.user.has_role('Employee') && !frappe.user.has_role('HR Manager')){
                alert("okkkkkkkk")
				$(".form-assignments").hide();
				$(".form-attachments").hide();
				$(".form-shared").hide();
				$(".form-tags").hide();
				$(".form-sidebar-stats").hide();
				$(".list-unstyled.sidebar-menu.text-muted").hide();
			}
		}
		
	},
});	

frappe.ui.form.on('Exit Interview', {
	refresh: function(frm) {
		cur_frm.fields_dict['custom_questionnaire'].grid.wrapper.find('.grid-add-row').hide();
    },

    setup: function (frm, cdt, cdn) {
        frm.fields_dict['custom_questionnaire'].grid.get_field('answers').get_query = function (frm, cdt, cdn) {
            var row = locals[cdt][cdn];
            return {
                query: "vastu.vastu.custom_scripts.exit_interview.exit_interview.get_answers_filters",
                filters: {
                    'questions': row.questions
                }
            };    
        }
},

    // refresh: function(frm ,cdt, cdn) {
    //     for (let i = 0; i < frm.doc.custom_questionnaire.length; i++) {
    //         console.log(frm.doc.custom_questionnaire[i].questions)
    //         if(frm.doc.custom_questionnaire[i].questions == "I am leaving Vastu because of"){
    //             console.log("Ok")
    //             frm.fields_dict.custom_questionnaire.grid.update_docfield_property("answers", "options",
    //             [""].concat(["val 1", "val 2", "val 3"])
    //             );
    //         }else{
    //             frm.fields_dict.custom_questionnaire.grid.update_docfield_property("answers", "options",
    //             [""].concat(["ok 1", "ok 2", "ok 3"])
    //             );
    //         }
    //       }

    //     var row = locals[cdt][cdn]
       
           
    // }
})       

// frappe.ui.form.on("Questionnaire", 'questions',function(frm,cdt,cdn) {

//     var row = locals[cdt][cdn];
//     if(row.questions == "I am leaving Vastu because of"){
//         console.log("Ok")
//         frm.fields_dict.custom_questionnaire.grid.update_docfield_property("answers", "options",
//         [""].concat(["Higher compenstaion",
//                      "Higher Role / Promotion", 
//                      "Vastu Work Environment",
//                      "Manager Rude / Negative Behaviour",
//                      "Better Work Life Balance - Late hours of working",
//                      " No recognition / award for good performance",
//                      "Difficulty in Working as no Policies / processes",
//                      "Unispiring Leadership Team",
//                      "Better Compensation",
//                      "Relationship with Manager",
//                      " Mismatch in Profile",
//                      "Shift Constraints",
//                      "Medical Reason",
//                      "Higher Studies",
//                      "Maternity",
//                      "Change of Industry",
//                      "Marriage",
//                      "Better Role",
//                      "Challenges in Technology usage",
//                      "Challenges in Process",
//                      "Challenges in Culture",
//                      "Location Constraint",
//                     ])
//         );
//     }else{
//         frm.fields_dict.custom_questionnaire.grid.update_docfield_property("answers", "options",
//         [""].concat(["Yes", "No"])
//         );
//     }

// });
frappe.ui.form.on("Exit Interview", {
	refresh(frm){
		if (frappe.user.has_role('HR Manager')){
			frm.set_df_property("interview_summary_section", "hidden", 0)
            frm.set_df_property("employee_status_section", "hidden", 0)
            frm.set_df_property("exit_questionnaire_section", "hidden", 0)
            frm.set_df_property("status", "read_only", 0)
		}
		else{
			frm.set_df_property("interview_summary_section", "hidden", 1)
            frm.set_df_property("employee_status_section", "hidden", 1)
            frm.set_df_property("exit_questionnaire_section", "hidden", 1)
            frm.set_df_property("status", "read_only", 1)
            
			
		}
	},
});