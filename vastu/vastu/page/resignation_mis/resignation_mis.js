// frappe.pages['resignation-mis'].on_page_load = function(wrapper) {
//     new MyPage(wrapper);
// }

// MyPage = Class.extend({
// 	init: function (wrapper) {
// 		this.page = frappe.ui.make_app_page({
// 			parent: wrapper,
// 			title: 'Resignation Ims',
// 			single_column: true
// 		});
// 		this.make();
// 		var a = gt_value().then(a => {
// 			$(a.message).appendTo(this.page.main);
// 		})


// 	},

//     make:function() {
//     $this = this
    
//     let field1 = this.page.add_field({
//         label: 'Employee',
//         fieldtype: 'Link',
//         fieldname: 'employee',
//         options: 'Employee',
//         onchange() {
//             gt_value(1).then(a => {
//                 frappe.run_serially([
//                     () => $('.t1').remove(),
//                     () => $(a.message).appendTo($this.page.main)
//                 ])
//             })
//             // console.log(field.get_value())
//             return	field.get_value();
//         }
//     });    
// 	// Add reload button
// 	this.page.add_inner_button(__('Reload'), function() {
// 		reloadPage();
// 	});

// 	// Add inner buttons
// 	this.page.add_inner_button(__('Print'), function() {
// 		self.print_pdf();
// 	});
   

 
//     },
// })


// function gt_value(with_fields) {
// 		if (with_fields === 1){
//             var employee = $("[data-fieldname='employee']")[1].value

// 		}
// 		return frappe.call({
// 			method: 'vastu.api.get_details_report',
// 			args: {
// 				employee: employee,
// 			},
// 			callback: function (r) {
// 				if (!r.exc) {
// 				return r.message
// 				}
// 			}
// 	});
// 	}