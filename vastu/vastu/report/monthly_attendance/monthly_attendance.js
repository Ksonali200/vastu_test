frappe.query_reports["Monthly Attendance"] = {
	filters: [
		{
            "label": __("From Date"),
            "fieldname": "from_date",
            "fieldtype": "Date",
            "width": 100,
			on_change: function () {
				let filter_based_on = frappe.query_report.get_filter_value("from_date");
				frappe.query_report.toggle_filter_display(
					"month",
					filter_based_on
				);
				frappe.query_report.refresh();
			},
        },
        {
            "label": __("To Date"),
            "fieldname": "to_date",
            "fieldtype": "Date",
            "width": 100,
        },
		{
			fieldname: "month",
			label: __("Month"),
			fieldtype: "Select",
			// reqd: 1,
			options: [
				{ value: "", label: "Select Month" }, // Blank option
				{ value: 1, label: "Jan" },
				{ value: 2, label: "Feb" },
				{ value: 3, label: "Mar" },
				{ value: 4, label: "Apr" },
				{ value: 5, label: "May" },
				{ value: 6, label: "June" },
				{ value: 7, label: "July" },
				{ value: 8, label: "Aug" },
				{ value: 9, label: "Sep" },
				{ value: 10, label: "Oct" },
				{ value: 11, label: "Nov" },
				{ value: 12, label: "Dec" },
			],
			on_change: function () {
				frappe.query_report.toggle_filter_display(
					"from_date",
				);
				frappe.query_report.toggle_filter_display(
					"to_date",
				);

				frappe.query_report.refresh();
			},


			
			// default: frappe.datetime.str_to_obj(frappe.datetime.get_today()).getMonth() + 1,
		},
		{
			fieldname: "year",
			label: __("Year"),
			fieldtype: "Select",
			reqd: 1,
		},
		{
			fieldname: "employee",
			label: __("Employee"),
			fieldtype: "Link",
			options: "Employee",
			get_query: () => {
				var company = frappe.query_report.get_filter_value("company");
				return {
					filters: {
						company: company,
					},
				};
			},
		},
		{
			fieldname: "company",
			label: __("Company"),
			fieldtype: "Link",
			options: "Company",
			// default: frappe.defaults.get_user_default("Company"),
			// reqd: 1,
		},
		{
			fieldname: "group_by",
			label: __("Group By"),
			fieldtype: "Select",
			options: ["", "Branch", "Grade", "Department", "Designation"],
		},
		{
			fieldname: "summarized_view",
			label: __("Summarized View"),
			fieldtype: "Check",
			Default: 0,
		},
	],
	onload: function () {
		return frappe.call({
			method: "vastu.vastu.report.monthly_attendance.monthly_attendance.get_attendance_years",
			callback: function (r) {
				var year_filter = frappe.query_report.get_filter("year");
				year_filter.df.options = r.message;
				year_filter.df.default = r.message.split("\n")[0];
				year_filter.refresh();
				year_filter.set_input(year_filter.df.default);
			},
		});
	},
	formatter: function (value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		const summarized_view = frappe.query_report.get_filter_value("summarized_view");
		const group_by = frappe.query_report.get_filter_value("group_by");

		if (group_by && column.colIndex === 1) {
			value = "<strong>" + value + "</strong>";
		}

		if (!summarized_view) {
			if ((group_by && column.colIndex > 3) || (!group_by && column.colIndex > 2)) {
				if (value == "P" || value == "WFH")
					value = "<span style='color:green'>" + value + "</span>";
				else if (value == "A") value = "<span style='color:red'>" + value + "</span>";
				else if (value == "HD") value = "<span style='color:orange'>" + value + "</span>";
				else if (value == "L") value = "<span style='color:#318AD8'>" + value + "</span>";
			}
		}

		return value;
	},
};
