/** @odoo-module **/

import { Component, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";

export class MyWidget extends Component {
    static template = "my_widget_module.MyWidget";

    setup() {
        this.state = useState({
            count: 0,
        });
    }
    increment() {
        this.state.count++;
    }
}

registry.category("actions").add("my_widget", MyWidget);