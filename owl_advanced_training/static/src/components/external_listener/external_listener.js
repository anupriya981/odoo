/** @odoo-module **/

import { Component, useState, useExternalListener } from "@odoo/owl";

export class ExternalListenerDemo extends Component {
    static template = "owl_advanced_training.ExternalListenerDemo";

    setup() {
        this.state = useState({
            windowWidth: window.innerWidth,
            windowHeight: window.innerHeight,
            // TODO (Task): Add state property for scroll position
             scrollY: window.scrollY,
                // NEW: State for the double-click field
            isEditable: false,
            textValue: "Double-click me to edit!"
        });

        // Listen to window resize
        useExternalListener(window, "resize", this.onResize);

        // TODO (Task): Add useExternalListener for window "scroll" event
         useExternalListener(window, "scroll", this.onScroll);
    }

    onResize() {
        this.state.windowWidth = window.innerWidth;
        this.state.windowHeight = window.innerHeight;

    }

    // TODO (Task): Implement onScroll handler to update state.scrollY
     onScroll() {
         this.state.scrollY = window.scrollY;

     }
//     onDoubleClick function
      onDoubleClick() {
        this.state.isEditable = !this.state.isEditable;
    }

    onInputChange(ev) {
        this.state.textValue = ev.target.value;
    }


}
