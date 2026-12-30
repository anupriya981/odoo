/** @odoo-module **/

import { Component, useState } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

// -------------------------------------------------------------------------
// Component A (Sender)
// -------------------------------------------------------------------------
class BusSender extends Component {
    static template = "owl_advanced_training.BusSender";

    setup() {
        // Access Odoo's core event bus via useService
        this.bus = useService("bus_service");
    }

    sendEvent() {
        // Trigger a custom event locally
        this.env.bus.trigger("TRAINING:CUSTOM_EVENT", { message: "Hello from Sender!" });
    }
}

// -------------------------------------------------------------------------
// Component B (Receiver)
// -------------------------------------------------------------------------
class BusReceiver extends Component {
    static template = "owl_advanced_training.BusReceiver";

    setup() {
        this.state = useState({ lastMessage: "" });

        // Listen to the custom event from the env bus
        this.env.bus.addEventListener("TRAINING:CUSTOM_EVENT", this.onCustomEvent.bind(this));

        // TODO (Task): Add a second listener
        // this.env.bus.addEventListener("TRAINING:SECOND_EVENT", this.onSecondEvent.bind(this));
    }

    onCustomEvent(ev) {
        this.state.lastMessage = ev.detail.message;
    }

    // TODO (Task): Implement handler for second listener
    // onSecondEvent(ev) {
    //     this.state.lastMessage = "Second Event: " + ev.detail.payload;
    // }
}

// -------------------------------------------------------------------------
// Parent Component (Topic 5: Bus Service)
// -------------------------------------------------------------------------
export class BusServiceDemo extends Component {
    static template = "owl_advanced_training.BusServiceDemo";
    static components = { BusSender, BusReceiver };
}
