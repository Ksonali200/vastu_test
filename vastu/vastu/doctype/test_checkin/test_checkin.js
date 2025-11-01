// // Copyright (c) 2025, Indictarns and contributors
// // For license information, please see license.txt

frappe.ui.form.on('Test Checkin', {
    refresh(frm) {
        // if (frm.is_new()) {
            frm.add_custom_button('Upload Checkins', async function() {
                const all_data = frm.doc.checkin || []; // your child table fieldname
                const total = all_data.length;

                if (!total) {
                    frappe.msgprint("No data found in child table.");
                    return;
                }

                const chunk_size = 1000;
                frappe.show_alert(`Found ${total} rows. Starting upload...`);

                // Sequential upload in batches of 1000
                for (let i = 0; i < total; i += chunk_size) {
                    const batch = all_data.slice(i, i + chunk_size);

                    // Safety check
                    if (!batch.length) continue;

                    // Call server — waits until batch completes
                    await frappe.call({
                        method: "vastu.vastu.doctype.test_checkin.test_checkin.addcheckin",
                        args: { data: JSON.stringify(batch) },
                        freeze: true,
                        freeze_message: `Uploading records ${i + 1} to ${Math.min(i + chunk_size, total)} of ${total}...`
                    });

                    frappe.show_alert(`✅ Uploaded ${Math.min(i + chunk_size, total)} / ${total}`);
                }

                frappe.msgprint("🎉 All records uploaded successfully — no rows skipped!");
            });
        // }
    },
});