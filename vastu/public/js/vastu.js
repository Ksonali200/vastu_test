// frappe.Application.prototype.setup_frappe_vue = function () {
//     Vue.prototype.__ = window.__;
//     Vue.prototype.frappe = window.frappe;
//     setTimeout(() => {
//         frappe.call({
//             'method': "vastu.api.get_employee_data",
//             args: {'user':frappe.session.user},

//             callback: (r) => {
//                 if (r.message[0] == 1) {
//                     let d = new frappe.ui.Dialog({
//                         title: 'Enter details',
//                         fields: [
//                             {
//                                 label: 'Employee',
//                                 fieldname: 'emergency_phone_number',
//                                 fieldtype: 'Data',
//                                 default: r.message[1].emergency_phone_number,
//                             },
                            
//                             {
//                                 label: ' Problem Description',
//                                 fieldname: 'problem_description',
//                                 fieldtype: 'Small Text',
//                                 default:r.message[1].name,
                                
//                             }
//                         ],
                
                    
//                         primary_action_label: 'Submit',
//                         primary_action: function () {
//                             console.log(d.get_values())
//                             var assign_to_service_engineer = d.get_values().assign_to_service_engineer
//                             var problem_description = d.get_values().problem_description
//                                 console.log(assign_to_service_engineer)
//                                 console.log(problem_description)
                                
                           
//                         },
//                     });
                    
//                     d.show();
//                     d.$wrapper.find('.modal-dialog').css("width", "100%");
//                     d.$wrapper.find('.modal-dialog').css("max-width", "100%");
//                     d.wrapper.find('.btn-modal-close').css("display", "none");
                    
//                 }
//             }
//         })
//     }, 600)
// }


$(document).ready(function(){
	alert("okiiiii");
	setTimeout(function(){
		alert("ok.....okkkkkk...")
		$(".d-flex").css({'visibility':'hidden'});
		$(".row-index").css({'visibility':'hidden'});
		$(".btn-open-row").css({'visibility':'hidden'});
		$(".btn-open-row").css({'visibility':'hidden'});
		$(".btn-open-row").css({'pointer-events:':'none'});
	}, 4000)
});