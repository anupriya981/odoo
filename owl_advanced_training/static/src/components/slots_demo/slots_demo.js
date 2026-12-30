/** @odoo-module **/

import { Component } from "@odoo/owl";

// -------------------------------------------------------------------------
// Layout Component (Defines slots)
// -------------------------------------------------------------------------
class CardLayout extends Component {
    static template = "owl_advanced_training.CardLayout";

    // In OWL, slots are passed via props.slots
    static props = {
        slots: {
            type: Object,
            shape: {
                header: { optional: true },
                default: { optional: true },
                footer: { optional: true },
                // TODO (Task): Add 'actions' slot shape
                // actions: { optional: true },
            }
        }
    };
}

// -------------------------------------------------------------------------
// Parent Component (Topic 4: t-slot & t-set-slot)
// -------------------------------------------------------------------------
export class SlotsDemo extends Component {
    static template = "owl_advanced_training.SlotsDemo";
    static components = { CardLayout };
}
