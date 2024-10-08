# import frappe

# @frappe.whitelist()
# def get_resignation_ims_data():
#     print("1111111111111111111111111111111111111111111111111111111111111111111111111111111")

#     # html = """
# 	# 		  <!DOCTYPE html>
# 	# 	<html lang="en">
# 	# 	<head>
# 	# 		<meta charset="UTF-8">
# 	# 		<meta name="viewport" content="width=device-width, initial-scale=1.0">
# 	# 		<title>Document</title>
# 	# 		<style>
# 	# 		body {{
# 	# 			font-family: Arial, sans-serif;
# 	# 			margin: 0;
# 	# 			padding: 0;
# 	# 		}}
# 	# 		.invoice-container {{
# 	# 			width: 95%;
# 	# 			margin: 0 auto;
# 	# 			/* background-color: #ffffff; */
# 	# 			/* box-shadow: 0 0 10px rgba(0, 0, 0, 0.1); */
# 	# 			padding: 10px;
# 	# 		}}
# 	# 		.invoice-header {{
# 	# 			text-align: center;
# 	# 			margin-bottom: 20px;
# 	# 			height: auto; /* Set height */
# 	# 		}}
# 	# 		.invoice-footer {{
# 	# 			display: flex;
# 	# 			justify-content: space-between;
# 	# 			align-items: center;
# 	# 			margin-top: 20px;
# 	# 		}}
# 	# 		.invoice-details {{
# 	# 			margin-bottom: 20px;
# 	# 			text-align: right;
# 	# 		}}
# 	# 		.invoice-items {{
# 	# 			width: 100%;
# 	# 			border-collapse: collapse;
# 	# 			margin-bottom: 20px;
# 	# 		}}

# 	# 		.invoice-items th, .invoice-items td  {{
# 	# 			border: 1px solid #ddd;
# 	# 			padding: 2px;
# 	# 			text-align: left;
# 	# 			font-size: 12px;
# 	# 		}}
# 	# 		.header-parent  {{
# 	# 			display: flex;
# 	# 			flex-direction: row;
# 	# 			justify-content: space-between;
# 	# 			height: 100px; /* Set the desired height */
# 	# 		}}
# 	# 		.first-part {{
# 	# 			width: 30%;
# 	# 			height: 100%;
				
# 	# 		}}
# 	# 		.second-part {{
# 	# 			width: 40%;
# 	# 			height: 100%;
				
# 	# 		}}
# 	# 		.third-part {{
# 	# 			width: 40%;
# 	# 			height: 100%;
				
# 	# 		}}
# 	# 		.header-table table {{
# 	# 			border-collapse: collapse; /* Collapse borders to remove default spacing */
# 	# 			width: 100%; /* Set table width to 100% */
# 	# 		}}

# 	# 		.header-table td, .header-table th {{
# 	# 			/* border: 1px solid black; Add border to cells */
# 	# 			padding: 0px; /* Add padding to cells */
# 	# 			margin: 0; /* Reset margin to 0 */
# 	# 			font-size: 12px;
# 	# 		}}
# 	# 		.header-table tr{{
# 	# 			height: 5px;

# 	# 		}}
# 	# 		.header-table td img {{
# 	# 			vertical-align: middle; /* Align image vertically in the cell */
# 	# 		}}
		
# 	# 	</style>
# 	# </head>