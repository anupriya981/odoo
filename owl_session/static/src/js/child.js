/** @odoo-module **/

import { Component,useState } from "@odoo/owl";
import { registry } from "@web/core/registry";

export class Child extends Component {
    static template = "owl_session.Child_new";

    static props = { name: { type: String, optional: true} }
      static defaultProps = {
   		name: "Hi guys",
    };
     static props = {
        increment: { type: Function },
    };
    onButtonClick() {
        // Triggering the function passed by the parent
        this.props.increment();
    }


}
registry.category("actions").add("child_new_tag", Child);
