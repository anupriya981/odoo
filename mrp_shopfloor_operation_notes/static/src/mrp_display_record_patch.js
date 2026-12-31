/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { MrpDisplayRecord } from "@mrp_workorder/mrp_display/mrp_display_record";
import { MrpLogNoteDialog } from "@mrp_workorder/mrp_display/dialog/mrp_log_note_dialog";
import { _t } from "@web/core/l10n/translation";

patch(MrpDisplayRecord.prototype, {
    async editLogNote(ev) {
        ev.stopPropagation();

        let operationName = "";
        if (this.props.record.resModel === "mrp.workorder") {
            operationName = this.props.record.data.display_name || this.props.record.data.name;
        }

        let currentLog = this.props.production.data.log_note || "";

        if (operationName && !currentLog.includes(`[${operationName}]`)) {
            let initialText = `[${operationName}] `;
            if (currentLog) {
                initialText = currentLog + "\n" + initialText;
            }
            // Update the temporary record so the dialog sees it immediately
            await this.props.production.update({ log_note: initialText });
        }

        const title = _t("Log Note");
        const reload = () => this.env.reload();
        const params = { body: "", record: this.props.production, reload, title };
        this.dialog.add(MrpLogNoteDialog, params);
    }
});
