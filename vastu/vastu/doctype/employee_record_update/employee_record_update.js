// frappe.ui.form.on('Employee Record Update', {
// 	refresh: function(frm) {
// 		{
// 			if (frappe.user.has_role('Employee')){	
// 				$(".form-assignments").hide();
// 				$(".form-attachments").hide();
// 				$(".form-shared").hide();
// 				$(".form-tags").hide();
// 				$(".form-sidebar-stats").hide();
// 				$(".list-unstyled.sidebar-menu.text-muted").hide();
// 			}
// 		}
		
// 	},
// });	
	

function onchange_load(property) {
	if(property == "marital_status"){
		$("[data-fieldname='marriage_date']").show()
	}else{
		$("[data-fieldname='marriage_date']").hide()
	}																																																																		
	  
}

frappe.ui.form.on('Employee Record Update', {
	setup: function(frm) {
		// frm.set_query("employee", function() {
		// 	return {
		// 		filters: {
		// 			"status": "Active"
		// 		}
		// 	};
		// });
	},
	refresh: function(frm) {
        if (
            !frm.is_new() &&
            (frappe.user_roles.includes("HR Manager") || frappe.user_roles.includes("System Manager"))
        ) {
            frm.add_custom_button('Reassign', () => {
                show_employee_assign_dialog(frm);
            });
        }

		cur_frm.fields_dict['update_details'].grid.wrapper.find('.grid-add-row').hide();
		cur_frm.fields_dict['update_details'].grid.add_custom_button(__('Add Row'), () => {
			if(!frm.doc.employee){
				frappe.msgprint(__("Please select Employee"));
				return;
			}
			console.log("Calling")
			frappe.call({
				method: 'vastu.vastu.doctype.employee_record_update.employee_record_update.get_employee_fields_label',
				args: {employee: frm.doc.employee},
				callback: function(r) {
					if(r.message){
						console.log("r.message",r.message)
						frappe.run_serially([
							() => show_dialog(frm, 'update_details', r.message),
							() => onchange_load()
						])
						
					}
				}
			});
		})
		// .addClass("btn btn-primary");

		// .........>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

		//  Family Details Dailog Box
		// cur_frm.fields_dict['family_details'].grid.wrapper.find('.grid-add-row').hide();
		// cur_frm.fields_dict['family_details'].grid.add_custom_button(__('Add Row'), () => {
		// 	if(!frm.doc.employee){
		// 		frappe.msgprint(__("Please select Employee"));
		// 		return;
		// 	}
		// 	show_dialog_family(frm)
		
		// })
		// .addClass("btn btn-primary");
		
		// .........>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
	}
});

var show_dialog = function(frm, table, field_labels) {
	
	var d = new frappe.ui.Dialog({
		title: "Update Property",
		fields: [
			{fieldname: "property", 
			 label: __('Select Property'), 
			 fieldtype:"Select", 
			 options: field_labels},

			{fieldname: "current", fieldtype: "Data", label:__('Current'), read_only: true},
			{fieldname: "field_html", fieldtype: "HTML"},
			// {fieldname: "app_link", fieldtype: "HTML", label:__('Links'),options: '<a href="https://myaadhaar.uidai.gov.in/genricDownloadAadhaar/en" target="_blank"><b>Upload e-Aadhar Card Copy – Click Here</b></a>',hidden:true},
			{fieldname: "marriage_date", fieldtype: "Date", label:__('Marrige Date'),hidden:true},
			{fieldname: "seb1", fieldtype: "Section Break"},
			{fieldname: "require_attachment", fieldtype: "Check",read_only: true,label: __('Required Attachment')},
			{fieldname: "cb1", fieldtype: "Column Break"},
			{fieldname: "attachment", fieldtype: "Attach"},
			
		], 
		primary_action_label: __('Add to Details'),
		primary_action: () => {
			
			var dataValues = d.get_values();
			if (dataValues['require_attachment'] ===1){
				if (!('attachment' in dataValues)) {
					frappe.throw('Please add a supporting document for changing the value of this property.');
				}
			}
			

			d.get_primary_btn().attr('disabled', true);
			if(d.data) {
				var input = $('[data-fieldname="field_html"] input');
				d.data.new = input.val();
				d.data.require_attachment = dataValues['require_attachment']
				if (dataValues['require_attachment']){
					d.data.attachment = dataValues['attachment']
				}
				d.data.marriage_date = dataValues['marriage_date']
				$(input).remove();

				add_to_details(frm, d, 'update_details');
			}
		}
	});
	d.fields_dict["property"].df.onchange = () => {
		let property = d.get_values().property;
		
		d.data.fieldname = property;
		if(!property){return;}
		frappe.call({
			method: 'hrms.hr.utils.get_employee_field_property',
			args: {employee: frm.doc.employee, fieldname: property},
			callback: function(r) {
				if(r.message){
					frappe.run_serially([
						() => {d.data.current = r.message.value;
							d.data.property = r.message.label;
							d.fields_dict.field_html.$wrapper.html("");
							const field = field_labels.find(field => field.value === property);
							d.set_value('require_attachment', field.attachment);
							d.set_value('current', r.message.value);
							render_dynamic_field(d, r.message.datatype, r.message.options, property);
							d.get_primary_btn().attr('disabled', false);
						},
						() => onchange_load(property)
					])
					
				}
			}
		});
	};

	d.get_primary_btn().attr('disabled', true);
	d.data = {};
	frappe.run_serially([
		() => d.show(),
		() => onchange_load()
	])
	// d.show();
	
};

var render_dynamic_field = function(d, fieldtype, options, fieldname) {
	frappe.run_serially([
		() => {
			d.data.new = null;
			if(d.data.fieldname == "l1_manager" || d.data.fieldname == "l2_manager" || d.data.fieldname == "hr_manager"){
				var dynamic_field = frappe.ui.form.make_control({
					df: {
						"fieldtype": fieldtype,
						"fieldname": fieldname,
						"options": options || '',
						change: function () {
							let value = d.get_value(fieldname);
							if (value === "Married") {
								d.set_df_property("marriage_date","hidden",false);
							} else {
								d.set_df_property("marriage_date","hidden",true);
							}
						},	
						
					},
					get_query: function () {
						return {
							query:"vastu.vastu.custom_scripts.employee_transfer.employee_transfer.role_wise_users",
							filters: {
								'role': d.data.fieldname,
								'enabled': 1,
							}
						}
					},
					
					parent: d.fields_dict.field_html.wrapper,
					only_input: false
				});
			}
			else{

				// if(d.data.fieldname == "name_as_per_aadhar"){
				// 	d.set_df_property("app_link","hidden",false);

				// } else 
				// 	{d.set_df_property("app_link","hidden",true);
				// }

				var dynamic_field = frappe.ui.form.make_control({
					df: {
						"fieldtype": fieldtype,
						"fieldname": fieldname,
						"options": options || '',
						change: function () {
							let value = dynamic_field.get_value();
							if (value === "Married") {
								d.set_df_property("marriage_date","hidden",false);
								// d.set_value('require_attachment', 1);

							} else 
								{d.set_df_property("marriage_date","hidden",true);
								// d.set_value('require_attachment', 0);
							}
							
						},
					},
					
					parent: d.fields_dict.field_html.wrapper,
					only_input: false
				});
			}
			
			dynamic_field.make_input();
			$(dynamic_field.label_area).text(__("New"));
			
		},
		() => {
			$("[data-fieldname='marital_status']").on('change', function() {
				if ($("[data-fieldname='marital_status']").length != 0 && $("[data-fieldname='marital_status']")[1].value == 'Married'){
					$("[data-fieldname='marriage_date']").show()
				}else{
					$("[data-fieldname='marriage_date']").hide()	
				}
			  });
		}
	])
	
};

var add_to_details = function(frm, d, table) {
	let data = d.data;
	console.log("2",data)
	if (data.fieldname) {
		if (validate_duplicate(frm, table, data.fieldname)) {
			frappe.show_alert({message:__("Property already added"), indicator:'orange'});
			return false;
		}
		if (data.current == data.new) {
			fappe.show_alert({message:__("Nothing to change"), indicator:'orange'});
			d.get_primary_btn().attr('disabled', false);
			return false;
		}
		frm.add_child(table, {
			fieldname: data.fieldname,
			property: data.property,
			current: data.current,
			new: data.new,
			require_attachment :data.require_attachment,
			add_attachment :data.attachment,
			marriage_date :data.marriage_date,
			// app_link :data.app_link,
		});
		frm.refresh_field(table);
		frm.fields_dict[table].grid.wrapper.find(".grid-add-row").hide();

		d.fields_dict.field_html.$wrapper.html("");
		d.set_value("property", "");
		d.set_value('current', "");
		d.set_value('require_attachment',0);
		d.set_value('attachment',"");
		d.set_value('marriage_date',"");
		// d.set_value('app_link',"");
		
		frappe.show_alert({message:__("Added to details"),indicator:'green'});
		d.data = {};
		d.hide()
		frm.save()
	} else {
		frappe.show_alert({message:__("Value missing"),indicator:'red'});
	}
};

var validate_duplicate =  function(frm, table, fieldname){
	let duplicate = false;
	$.each(frm.doc[table], function(i, detail) {
		if(detail.fieldname === fieldname){
			duplicate = true;
			return;
		}
	});
	return duplicate;
};



// var show_dialog_family = function(frm) {
	
// 	var d = new frappe.ui.Dialog({
// 		title: "Update Property",
// 		fields: [
			
// 			{fieldname: "full_name", fieldtype: "Data", label:__('Full Name')},
// 			{fieldname: "date_of_birth", fieldtype: "Date", label:__('Date of Birth')},
// 			{fieldname: "age", fieldtype: "Data", label:__('Age')},
// 			{fieldname: "relation", fieldtype: "Select", options:"\nSpouse\nFather\nMother\nDaughter\nSon", label:__('Relation')},
// 			{fieldname: "gender", fieldtype: "Link", options:"Gender", label:__('Gender')},
			
// 		], 
// 		primary_action_label: __('Add to Details'),
// 		primary_action: () => {
			
// 			var dataValues = d.get_values();
// 			console.log("....................>",dataValues)

// 			if(d.data) {
				
// 				add_to_family_details(frm, d, 'family_details');
// 			}
// 		}
// 	});

// 	d.get_primary_btn().attr('disabled', false);
// 	d.data = {};
// 	frappe.run_serially([
// 		() => d.show(),
// 		() => onchange_load()
// 	])
	
// };


// var add_to_family_details = function(frm, d, table) {
// 	let data = d.get_values();
// 	console.log(".........",data)
// 	if (data.full_name) {
		
// 		frm.add_child(table, {
// 			full_name: data.full_name,
// 			date_of_birth: data.date_of_birth,
// 			age :data.age,
// 			relation :data.relation,
// 			gender :data.gender,
// 		});
// 		frm.refresh_field(table);
// 		frm.fields_dict[table].grid.wrapper.find(".grid-add-row").hide();
		
// 		frappe.show_alert({message:__("Added to details"),indicator:'green'});
// 		d.data = {};
// 		d.hide()
// 		frm.save()
// 	} else {
// 		frappe.show_alert({message:__("Value missing"),indicator:'red'});
// 	}
// };






frappe.ui.form.on('Employee Record Update', 'get_family_detail' ,function(frm,  cdt, cdn){
	frappe.call({
		doc : frm.doc,
        method: 'get_family_details',
        args: {

            'employee': frm.doc.employee,
			
        },
		callback: function (r) {
			
			// family_details Table
			frm.doc.family_details = [];
			for (let i = 0; i < r.message.custom_family_details.length; i++) {
			frm.add_child('family_details', {
				'full_name': r.message.custom_family_details[i].full_name,
				'date_of_birth': r.message.custom_family_details[i].date_of_birth,
				'age': r.message.custom_family_details[i].age,
				'gender': r.message.custom_family_details[i].gender,
				'relation': r.message.custom_family_details[i].relation,
			})}

			frm.refresh_field('family_details')
		}
	});

})	



// frappe.ui.form.on('Employee Record Update', {
//     refresh(frm) {
//         if (
//             !frm.is_new() &&
//             (frappe.user_roles.includes("HR Manager") || frappe.user_roles.includes("System Manager"))
//         ) {
//             frm.add_custom_button('Reassign', () => {
//                 show_employee_assign_dialog(frm);
//             });
//         }
//     }
// });

function show_employee_assign_dialog(frm) {
    let dialog = new frappe.ui.Dialog({
        title: 'Assign Managers',
        fields: [
            {
                fieldname: 'l1_check',
                label: 'L1 Manager',
                fieldtype: 'Check',
                change: function () {
                    if (dialog.get_value('l1_check')) {
                        get_users_with_role('L1 Manager', function(users, user_map) {
                            dialog.set_df_property('l1_manager_select', 'options', [''].concat(users));
                            dialog.fields_dict['l1_manager_select'].refresh();
                            dialog.l1_map = user_map;
                        });
                    }
                }
            },
            {
                fieldname: 'l1_manager_select',
                label: 'Select L1 Manager',
                fieldtype: 'Select',
                depends_on: 'eval:doc.l1_check',
                options: []
            },
            {
                fieldname: 'hr_check',
                label: 'HR Manager',
                fieldtype: 'Check',
                change: function () {
                    if (dialog.get_value('hr_check')) {
                        get_users_with_role('HR Manager', function(users, user_map) {
                            dialog.set_df_property('hr_manager_select', 'options', [''].concat(users));
                            dialog.fields_dict['hr_manager_select'].refresh();
                            dialog.hr_map = user_map;
                        });
                    }
                }
            },
            {
                fieldname: 'hr_manager_select',
                label: 'Select HR Manager',
                fieldtype: 'Select',
                depends_on: 'eval:doc.hr_check',
                options: []
            },
        ],
        primary_action_label: 'Assign',
        primary_action(values) {
            if (values.l1_check && values.l1_manager_select) {
                frm.set_value('l1_manager', values.l1_manager_select);
                frm.set_value('l1_manager_name', dialog.l1_map?.[values.l1_manager_select] || '');
            }
            if (values.hr_check && values.hr_manager_select) {
                frm.set_value('hr_manager', values.hr_manager_select);
                frm.set_value('hr_manager_name', dialog.hr_map?.[values.hr_manager_select] || '');
            }
            frm.save();
            dialog.hide();
        }
    });

    dialog.show();
}

function get_users_with_role(role, callback) {
    frappe.call({
        method: "vastu.api.get_users_by_role",
        args: {
            role: role
        },
        callback: function (r) {
            if (r.message) {
                const user_options = r.message;
                const user_map = {};
                user_options.forEach(user => {
                    const full_name = user.label.split(' (')[0];
                    user_map[user.value] = full_name;
                });
                callback(user_options, user_map);
            }
        }
    });
}

frappe.ui.form.on('Employee Record Update', {
    onload(frm) {
        const allowed_roles = ['HR Manager', 'System Manager'];
        const has_permission = allowed_roles.some(role => frappe.user.has_role(role));

        if (!has_permission) {
            function disableSidebar() {
                // Hide sidebar & toggle
                frm.page.sidebar.hide();
                frm.page.wrapper.find('.sidebar-toggle').hide();

                // Remove content inside sidebar (extra safety)
                frm.page.sidebar.empty();

                // Block show/toggle permanently
                frm.page.sidebar.show = function () {};
                frm.page.sidebar.toggle = function () {};
            }

            // Initial call
            disableSidebar();

            // Reapply when form is refreshed
            frm.refresh = (function(original_refresh) {
                return function() {
                    original_refresh.apply(this, arguments);
                    disableSidebar();
                };
            })(frm.refresh);

            // Watch for DOM changes and hide sidebar again if shown
            const observer = new MutationObserver(() => {
                if (frm.page.sidebar.is(':visible')) {
                    disableSidebar();
                }
            });

            observer.observe(frm.page.wrapper[0], {
                childList: true,
                subtree: true,
            });
        }
    }
});
