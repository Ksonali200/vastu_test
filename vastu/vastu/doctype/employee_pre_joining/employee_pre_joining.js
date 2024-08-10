// Copyright (c) 2024, Indictarns and contributors
// For license information, please see license.txt
frappe.ui.form.on('Employee Pre Joining', {
	refresh: function(frm) {
		{
			if (frappe.user.has_role('Applicant')){	
				$(".form-assignments").hide();
				$(".form-attachments").hide();
				$(".form-shared").hide();
				$(".form-tags").hide();
				$(".form-sidebar-stats").hide();
				$(".list-unstyled.sidebar-menu.text-muted").hide();
			}
		}
		
	},
	onload: function(frm){
		if(!cur_frm.doc.personal_email_id || cur_frm.doc.personal_email_id == null || cur_frm.doc.personal_email_id == undefined){
			var user = frappe.session.user
			frm.set_value('personal_email_id', user);
		}
	},
	custom_download_medical_fitness_form:function(frm){
		return frappe.call({
			method: "vastu.vastu.doctype.employee_pre_joining.employee_pre_joining.download_medical_fitness",
			args:{'company':frm.doc.company},
			callback: function (r) {
				let file_url = r.message;
				file_url = file_url.replace(/#/g, "%23");
				window.open(file_url);
			},
		});
	},
	custom_download_self_declaration_form:function(frm){
		return frappe.call({
			method: "vastu.vastu.doctype.employee_pre_joining.employee_pre_joining.download_self_declaration_form",
			args:{'company':frm.doc.company},
			callback: function (r) {
				let file_url = r.message;
				file_url = file_url.replace(/#/g, "%23");
				window.open(file_url);
			},
		});
	},
	custom_download_hr_compliance_form:function(frm){
		return frappe.call({
			method: "vastu.vastu.doctype.employee_pre_joining.employee_pre_joining.download_hr_form",
			args:{'company':frm.doc.company},
			callback: function (r) {
				let file_url = r.message;
				file_url = file_url.replace(/#/g, "%23");
				window.open(file_url);
			},
		});
	}
});


frappe.ui.form.on('Employee Pre Joining', {

	setup:function(frm){
		// if (frm.doc.employee_name)
			{
			if (frappe.user.has_role('Pre joining approver')){	
				
				frm.set_df_property('comments', 'read_only', 0);
			}

			else{
			
				frm.set_df_property('comments', 'read_only', 1);	
			}
		
		}

	},
	
});


frappe.ui.form.on('Employee Pre Joining', 'opt_mediclaim',function (frm, cdt, cdn){
	if(frm.doc.opt_mediclaim == "Single Parent"){
		// 	console.log(doc.opt_mediclaim)
			frm.fields_dict['custom_nominees'].grid.get_field('nominee_relation').get_query = function(doc, cdt, cdn) {
			var child = locals[cdt][cdn]; 
			
				return { 
					     filters:[ ['name1', 'in', ['Father','Mother']],]
					   } 
				}
		}
	
});

frappe.ui.form.on('Employee Pre Joining', 'parents',function (frm, cdt, cdn){
	if(frm.doc.parents == "Parents"){
			frm.fields_dict['custom_nominees'].grid.get_field('nominee_relation').get_query = function(doc, cdt, cdn) {
			var child = locals[cdt][cdn]; 
			
				return { 
					     filters:[ ['name1', 'in', ['Father','Mother']],]
					   } 
				}
		}

	if(frm.doc.parents == "Parent in-laws"){
		frm.fields_dict['custom_nominees'].grid.get_field('nominee_relation').get_query = function(doc, cdt, cdn) {
		var child = locals[cdt][cdn]; 
		
			return { 
						filters:[ ['name1', 'in', ['Father- in Law','Mother- in Law']],]
					} 
			}
	}	
	
});
// frappe.ui.form.on('Employee Pre Joining', {
//     refresh(frm) {
//         setTimeout(() => {
// 			cur_frm.page.remove_inner_button(__('Duplicate'),  __('...'));
//         }, 10);
//     }
// });
frappe.ui.form.on('Employee Pre Joining', {
    refresh: function(frm) {
        frm.page.menu.find('[data-label="Menu"],[data-label="Duplicate"]').parent().parent().remove();
		frm.page.menu.find('[data-label="Menu"],[data-label="Delete"]').parent().parent().remove();
		frm.page.menu.find('[data-label="Menu"],[data-label="Links"]').parent().parent().remove();
		frm.page.menu.find('[data-label="Menu"],[data-label="Email"]').parent().parent().remove();
		frm.page.menu.find('[data-label="Menu"],[data-label="Print"]').parent().parent().remove();
		frm.page.menu.find('[data-label="Menu"],[data-label="Copy to Clipboard"]').parent().parent().remove();
    }
});