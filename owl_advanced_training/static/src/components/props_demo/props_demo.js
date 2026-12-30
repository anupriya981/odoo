/** @odoo-module **/

import { Component, useState } from "@odoo/owl";

// -------------------------------------------------------------------------
// Child Component
// -------------------------------------------------------------------------
class PropsChild extends Component {
    static template = "owl_advanced_training.PropsChild";

    // In OWL, we can optionally define a props object to validate them.
    static props = {
        title: { type: String, optional: true },
        count: { type: Number },
        // TODO (Task): Add the callback prop definition here
        // onUpdateCount: { type: Function, optional: true },
    };

    // TODO (Task): Add a method to trigger the callback
    // incrementFromChild() {
    //     if (this.props.onUpdateCount) {
    //         this.props.onUpdateCount(this.props.count + 1);
    //     }
    // }
}

// -------------------------------------------------------------------------
// Parent Component (Topic 3: t-component & t-props)
// -------------------------------------------------------------------------
export class PropsDemo extends Component {
    static template = "owl_advanced_training.PropsDemo";
    static components = { PropsChild };

    setup() {
        this.state = useState({
            count: 0
        });
    }

    incrementCount() {
        this.state.count++;
    }

    // TODO (Task): Implement the method that will be passed as a prop
    // updateCountFromChild(newCount) {
    //     this.state.count = newCount;
    // }
}
