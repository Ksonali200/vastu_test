frappe.ui.form.on('Appraisal Cycle', {
    custom_branch: function (frm) {
        if (frm.doc.custom_branch && frm.doc.custom_branch.length > 0) {
            let branch_names = frm.doc.custom_branch.map(row => row.branch_name); 

            let branch_text = branch_names.join(', ');

            frm.set_value('custom_branch_1', branch_text);
        } else {
            frm.set_value('custom_branch_1', '');
        }
    }
});
