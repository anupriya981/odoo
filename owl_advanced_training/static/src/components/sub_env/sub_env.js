/** @odoo-module **/

import { Component, useSubEnv, useState } from "@odoo/owl";

// -------------------------------------------------------------------------
// Child Component
// -------------------------------------------------------------------------
export class SubEnvChild extends Component {
    static template = "owl_advanced_training.SubEnvChild";

    // The child will read directly from this.env, which is inherited
    // from the parent due to the OWL environment tree.

     updateVersionTwo() {
        this.state.topicVersion++;
    }
}

// -------------------------------------------------------------------------
// Parent Component (Topic 1: useSubEnv)
// -------------------------------------------------------------------------
export class SubEnvDemo extends Component {
    static template = "owl_advanced_training.SubEnvDemo";
    static components = { SubEnvChild };

    setup() {
        this.state = useState({topicVersion: 1 });

        // Parent sets a new property on the environment.
        // This makes `this.env.trainingTopic` available to ALL child components.
        useSubEnv({
            trainingTopic: "Understanding useSubEnv",

            // TODO (Task): Add a new env property here e.g. `studentLevel: "Advanced"`
             studentLevel: "Advanced",
             topicVersion: this.state,
        });
    }

    get workshopData(){
        return this.state.workshop
    }

    updateVersion() {
        this.state.topicVersion++;

        // Notice that modifying state triggers re-renders, but the initial
        // env properties set during setup() remain static unless explicitly updated
        // via state bound to the environment (a more complex pattern).
    }
}
