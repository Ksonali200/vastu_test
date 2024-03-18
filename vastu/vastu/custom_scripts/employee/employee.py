import frappe


@frappe.whitelist()
def get_branch(branch,company):
	if branch and company:
		branch_doc = frappe.get_doc("Branch",branch)
		if branch_doc:
			for entity in branch_doc.get('custom_entity_manager'):
				if entity.get('company') == company:
					return entity.get('cost_center')


