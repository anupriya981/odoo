/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { useState } from "@odoo/owl";
import { SignTemplateControlPanel } from "@sign/backend_components/sign_template/sign_template_control_panel";

patch(SignTemplateControlPanel.prototype, {
    setup() {
        super.setup();

        // Boolean state controlling Sign Now visibility
        this.signNowState = useState({
            enabled: false, // default OFF
        });
    },

    toggleSignNow() {
        this.signNowState.enabled = !this.signNowState.enabled;
    },
});
