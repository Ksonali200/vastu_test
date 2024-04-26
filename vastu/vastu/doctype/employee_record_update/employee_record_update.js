// Copyright (c) 2022, Indictrans and contributors
// For license information, please see license.txt


frappe.ui.form.on('Employee Record Update', {
	setup: function(frm) {
		frm.set_query("employee", function() {
			return {
				filters: {
					"status": "Active"
				}
			};
		});
	},
	refresh: function(frm) {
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
						show_dialog(frm, 'update_details', r.message);
					}
				}
			});
		})
	}
});

var show_dialog = function(frm, table, field_labels) {
	var d = new frappe.ui.Dialog({
		title: "Update Property",
		fields: [
			{fieldname: "property", label: __('Select Property'), fieldtype:"Select", options: field_labels},
			{fieldname: "current", fieldtype: "Data", label:__('Current'), read_only: true},
			{fieldname: "field_html", fieldtype: "HTML"},
			{fieldname: "marrige_date", fieldtype: "Date", label:__('Marrige Date')},
			{fieldname: "seb1", fieldtype: "Section Break"},
			{fieldname: "require_attachment", fieldtype: "Check",read_only: true,label: __('Required Attachment')},
			{fieldname: "cb1", fieldtype: "Column Break"},
			{fieldname: "attachment", fieldtype: "Attach"},
			
		], 
		primary_action_label: __('Add to Details'),
		primary_action: () => {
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
					d.data.current = r.message.value;
					d.data.property = r.message.label;
					d.fields_dict.field_html.$wrapper.html("");
					const field = field_labels.find(field => field.value === property);
					console.log(field.attachment)
					d.set_value('require_attachment', field.attachment);
					d.set_value('current', r.message.value);
					render_dynamic_field(d, r.message.datatype, r.message.options, property);
					d.get_primary_btn().attr('disabled', false);
				}
			}
		});
	};
	//  d.fields_dict["field_html"].df.onchange = () => {
	// 		let field_html = d.get_values().field_html;
	// 		console.log("------------****", field_html)
			
	// 	};


	d.get_primary_btn().attr('disabled', true);
	d.data = {};
	d.show();
};

var render_dynamic_field = function(d, fieldtype, options, fieldname) {
	// frappe.run_serially([
	// 	() => {
	// 		console.log("fieldname", fieldname);
	// 		d.data.new = null;
	// 		var dynamic_field = frappe.ui.form.make_control({
	// 			df: {
	// 				"fieldtype": fieldtype,
	// 				"fieldname": fieldname,
	// 				"options": options || ''
	// 			},
	// 			parent: d.fields_dict.field_html.wrapper,
	// 			only_input: false
	// 		});
	// 		dynamic_field.make_input();
	// 		$(dynamic_field.label_area).text(__("New"));
	// 	},
	// 	() => {
	// 		d.fields_dict["field_html"].df.onchange = () => {
	// 			let field_html = d.get_values().field_html;
	// 			console.log("------------****", field_html)
				
	// 		};
	// 	}
	// ])
	console.log("fieldname", fieldname);
	d.data.new = null;
	var dynamic_field = frappe.ui.form.make_control({
		df: {
			"fieldtype": fieldtype,
			"fieldname": fieldname,
			"options": options || ''
		},
		parent: d.fields_dict.field_html.wrapper,
		only_input: false
	});
	dynamic_field.make_input();
	$(dynamic_field.label_area).text(__("New"));
	console.log("////")
	// console.log(d.fields_dict["field_html"])
	// d.fields_dict["field_html"].df.onchange = () => {
	// 	let field_html = d.get_values().field_html;
	// 	console.log("------------****", field_html)
		
	// };
};

var add_to_details = function(frm, d, table) {
	console.log("--------------------------")
	console.log(d)
	console.log("--------------------------")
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
		});
		frm.refresh_field(table);
		frm.fields_dict[table].grid.wrapper.find(".grid-add-row").hide();

		d.fields_dict.field_html.$wrapper.html("");
		d.set_value("property", "");
		d.set_value('current', "");
		d.set_value('require_attachment',0);
		d.set_value('attachment',"");
		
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