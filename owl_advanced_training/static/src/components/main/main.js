/** @odoo-module **/

import { Component } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

// Import all sub-components here later
import { SubEnvDemo } from "../sub_env/sub_env";
import { ExternalListenerDemo } from "../external_listener/external_listener";
import { PropsDemo } from "../props_demo/props_demo";
import { SlotsDemo } from "../slots_demo/slots_demo";
import { BusServiceDemo } from "../bus_service_demo/bus_service_demo";
import { RealtimeBusDemo } from "../realtime_bus/realtime_bus";
import { SyntheticEventsDemo } from "../synthetic_events/synthetic_events";

export class MainTrainingComponent extends Component {
    static template = "owl_advanced_training.Main";
    static components = {
        SubEnvDemo,
        ExternalListenerDemo,
        PropsDemo,
        SlotsDemo,
        BusServiceDemo,
        RealtimeBusDemo,
        SyntheticEventsDemo,
    };
}

registry.category("actions").add("owl_advanced_training.main", MainTrainingComponent);
