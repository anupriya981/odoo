/** @odoo-module **/

import { Component, useState, onWillStart, onWillDestroy } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class RealtimeBusDemo extends Component {
    static template = "owl_advanced_training.RealtimeBusDemo";

    setup() {
        this.busService = useService("bus_service");

        this.state = useState({
            notifications: [],
            // TODO (Task): Store info for second channel
            // secondChannelMsgs: [],
        });

        // 1. Add Chanel
        this.busService.addChannel("training_demo_channel");

        // TODO (Task): Add a second channel
        // this.busService.addChannel("training_advanced_channel");

        // 2. Subscribe to notifications
        this.busService.subscribe("training_demo_channel", this.handleNotification.bind(this));

        // TODO (Task): Subscribe to second channel
        // this.busService.subscribe("training_advanced_channel", this.handleAdvancedNotification.bind(this));

        // 3. Start the bus if not already started
        this.busService.start();

        onWillDestroy(() => {
            // Note: Standard bus_service in Odoo automatically manages connections, 
            // but for specific subscriptions we might want to clean up or unsubscribe if supported.
            // Often, it's tied to the environment lifecycle.
        });
    }

    handleNotification(payload) {
        this.state.notifications.push(payload);
    }

    // TODO (Task): Implement handler for second channel
    // handleAdvancedNotification(payload) {
    //     this.state.secondChannelMsgs.push(payload);
    // }

    // Helper to simulate backend pushing a notification
    simulateBackendPush() {
        // Normally, backend Python code does:
        // env['bus.bus']._sendone('training_demo_channel', 'notification_type', {'message': 'Realtime data!'})
        // For pure frontend demo, we can simulate the callback if needed, but here we just
        // dispatch manually simulating a websocket update:
        this.env.services.bus_service.trigger("notification", [{
            type: "training_demo_channel",
            payload: { message: "Simulated Backend Realtime Push!" }
        }]);
    }
}
