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
		]
	)
	return data

