from frappe import _


def get_dashboard_for_employee(data):
	data["transactions"].extend(
		[
			{
				"label": _("Confirmation"),
				"items": [
					"Employee Confirmation",
				],
			},
			{
				"label": _("Resignation"),
				"items": [
					"Employee Resignation",
					"Employee Termination",
					"Employee Absconding",

				],
			},
			{
				"label": _("Performance Improvement Plan"),
				"items": [
					"Employee Performance Improvement Plan",
				],
			},
			

			{
				"label": _("Other"),
				"items": [
					"Employee Record Update",
					"Employee Joining Date Confirmation",

				],
			}
			

		]
	)
	return data

