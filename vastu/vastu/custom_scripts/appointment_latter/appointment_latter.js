// frappe.ui.form.on('Appointment Letter', {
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

frappe.ui.form.on('Appointment Letter', {
	custom_employee:function(frm){
			frappe.call({
				method: "vastu.vastu.custom_scripts.appointment_latter.appointment_latter.get_job_applicant",
				args: {
					custom_employee:cur_frm.doc.custom_employee,
				},
				callback: function (r) {
					if (r.message){
						console.log(r.message)
						frm.doc.job_applicant = r.message
						frm.refresh_field('job_applicant')
					}
				},
			});
	},
	})


frappe.ui.form.on('Appointment Letter', {
	refresh(frm) {
		frm.add_custom_button(__('Send E-Sign'), function(){
			frappe.call({
				method: "vastu.vastu.custom_scripts.appointment_latter.appointment_latter.esign_process",
				args: {
					doc:frm.doc.name, 
				},
				callback: function (r) {
					if(r.message[3] == 1){
						frappe.require('/assets/vastu/js/api.js', () => {
						var options = {
							environment: r.message[0],
							callback: function (response) {
								if (response.hasOwnProperty("error_code")) {
									return console.log("error occurred in process");
								}
								console.log("Signing completed successfully");
							}
							,
							redirect_url: "https://vhfc-uat.frappe.cloud/api/method/vastu.api.get_esign_success_data?docid="+r.message[1],
				            // redirect_url: "http://127.0.0.1:8000/api/method/vastu.api.get_esign_success_data?docid="+r.message[1],
								theme : {
									primaryColor: "#AB3498",
									secondaryColor: "#000000" }
						}
						var digio = new Digio(options);
						var documentId = r.message[1];
						var identifier = r.message[2];

						var xxxx = 'https://ext.digio.in/#/gateway/login/'+r.message[1]+'/'+ Math.random().toString(36).slice(2)+'/'+r.message[2]+'?sdkver=9.0&redirect_url=https://vhfc-uat.frappe.cloud/api/method/vastu.api.get_esign_success_data?docid='+r.message[1]+'&method=otp&theme={"PRIMARY_COLOR":"%23AB3498","SECONDARY_COLOR":"%23000000"}'
						// var xxxx = 'https://ext.digio.in/#/gateway/login/'+r.message[1]+'/'+ Math.random().toString(36).slice(2)+'/'+r.message[2]+'?sdkver=9.0&redirect_url=http://127.0.0.1:8000/api/method/vastu.api.get_esign_success_data?docid='+r.message[1]+'&method=otp&theme={"PRIMARY_COLOR":"%23AB3498","SECONDARY_COLOR":"%23000000"}'

						console.log(xxxx)
						frappe.call({
							method: "vastu.vastu.custom_scripts.appointment_latter.appointment_latter.email_esign_url",
							args: {
								doc:frm.doc.name,
								url: xxxx 
							},
							callback: function (r) {

							}
						})
						
					})
						frappe.msgprint("Esign Notification Sent to Applicant")
					}else{
						frappe.msgprint("Something Went Wrong !")
					}
				},
			});
		}).removeClass("btn-default").addClass("btn-success").css({'color':'white','font-weight': 'bold'});
		}
	})	
