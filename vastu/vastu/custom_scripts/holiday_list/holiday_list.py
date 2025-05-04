import frappe
from hrms.utils.holiday_list import get_holiday_dates_between



def custom_get_holiday_dates_between(
    holiday_list: str,
    start_date: str,
    end_date: str,
    skip_weekly_offs: bool = False,
) -> list:
    Holiday = frappe.qb.DocType("Holiday")
    print(".................................Holiday...................................",Holiday)
    query = (
        frappe.qb.from_(Holiday)
        .select(Holiday.holiday_date)
        .where((Holiday.parent.isin(holiday_list)) & (Holiday.holiday_date.between(start_date, end_date)))
        .orderby(Holiday.holiday_date)
    )

    if skip_weekly_offs:
        query = query.where(Holiday.weekly_off == 0)

    return query.run(pluck=True)

get_holiday_dates_between = custom_get_holiday_dates_between