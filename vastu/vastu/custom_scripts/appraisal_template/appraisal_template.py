import frappe
from frappe.utils import flt
from frappe import _
from hrms.mixins.appraisal import AppraisalMixin
from frappe.desk.reportview import get_match_cond

def validate(doc,method):
    for i in doc.goals:
        weightage = 0
        for j in doc.rating_criteria:
            print("..........11..........",i.key_result_area)
            print("............2222........",j.custom_kra_)
            if i.key_result_area == j.custom_kra_:
                weightage += j.per_weightage
        if weightage != 100:
            frappe.throw("Total weightage for <b>{0}</b> must add up to 100. Currently, it is <b>{1}%</b>".format(i.key_result_area,weightage))        

        
    x_weightage = 0
    for j in doc.goals:
        x_weightage += j.per_weightage
    if x_weightage != 100:
        frappe.throw("Total weightage for <b>KRA</b> must add up to 100. Currently, it is <b>{0}%</b>".format(x_weightage))         


    for k in doc.goals:
        criteria = []
        for kk in doc.rating_criteria:
            if k.key_result_area == kk.custom_kra_:
                if kk.criteria in criteria:
                    frappe.throw("<b>{0}</b> Criteria is Alredy Used for <b>{1}</b> KRA".format(kk.criteria, kk.custom_kra_))
                else:
                    criteria.append(kk.criteria)

@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_filters(doctype, txt, searchfield, start, page_len, filters):
    d_query = """SELECT name from `tabEmployee Feedback Criteria` tefc where tefc.custom_kra = '{kra}' """.format(**{
            'key': searchfield,
            'mcond': get_match_cond(doctype),
            'kra': filters.get('kra')
        })
    query = frappe.db.sql(d_query, {
                                'txt': "%{}%".format(txt),
                                '_txt': txt.replace("%", ""),
                                'start': start,
                                'page_len': page_len
                            })
    return query   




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