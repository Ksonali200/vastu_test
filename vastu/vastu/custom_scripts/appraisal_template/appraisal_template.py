import frappe
from frappe.utils import flt
from frappe import _
from hrms.mixins.appraisal import AppraisalMixin
from frappe.desk.reportview import get_match_cond

def validate(doc,method):
    for i in doc.goals:
        weightage = 0
        for j in doc.rating_criteria:
            if i.key_result_area == j.custom_kra_:
                weightage += j.per_weightage
        if weightage != 100:
            frappe.throw("Total weightage for <b>{0}</b> must add up to 100. Currently, it is <b>{1}%</b>".format(i.key_result_area,weightage))        

        


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_filters(doctype, txt, searchfield, start, page_len, filters):
    print("...........1111")
    print("...........11122221",filters)
    d_query = """SELECT name from `tabEmployee Feedback Criteria` tefc where tefc.custom_kra = '{kra}' """.format(**{
            'key': searchfield,
            'mcond': get_match_cond(doctype),
            'kra': filters.get('kra')
        })
    print("-----------------",d_query)    
    query = frappe.db.sql(d_query, {
                                'txt': "%{}%".format(txt),
                                '_txt': txt.replace("%", ""),
                                'start': start,
                                'page_len': page_len
                            })
    return query   

    # else:
    #     query = frappe.db.sql("""SELECT name from `tabExit Interview Answers` teia WHERE teia.name in ("Yes", "No")""")
    #     return query  




def validate_total_weightage(self, table_name: str, table_label: str) -> None:
    if not self.get(table_name):
        return

    total_weightage = sum(flt(d.per_weightage) for d in self.get(table_name))

    # if flt(total_weightage, 2) != 100.0:
    # 	frappe.throw(
    # 		_("Total weightage for all {0} must add up to 100. Currently, it is {1}%").format(
    # 			frappe.bold(_(table_label)), total_weightage
    # 		),
    # 		title=_("Incorrect Weightage Allocation"),
    # 	)

AppraisalMixin.validate_total_weightage = validate_total_weightage