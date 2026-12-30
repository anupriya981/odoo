/** @odoo-module **/

import { Component, useState } from "@odoo/owl";

export class SyntheticEventsDemo extends Component {
    static template = "owl_advanced_training.SyntheticEventsDemo";

    setup() {
        this.state = useState({
            normalClicks: 0,
            syntheticClicks: 0,
            logMessage: "No clicks yet."
        });
    }

    onNormalClick(ev) {
        // Normal click handler
        // Stop bubbling so parent isn't triggered for native demo purposes if nested.
        ev.stopPropagation();
        this.state.normalClicks++;
        this.state.logMessage = `Normal click registered at ${new Date().toLocaleTimeString()}`;
    }

    onSyntheticClick(ev) {
        // Synthetic events pass a payload natively via ev.detail
        // e.g., t-on-click.synthetic="onSyntheticClick"
        this.state.syntheticClicks++;
        const payload = ev.detail || "No Payload";
        this.state.logMessage = `Synthetic click registered payload: ${payload}`;
    }

    // Parent handler to show bubbling of normal vs synthetic
    onWrapperClick(ev) {
        console.log("Wrapper clicked", ev);
    }
}
