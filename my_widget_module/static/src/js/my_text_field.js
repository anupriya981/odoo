/** @odoo-module **/

import { Component } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

export class MyTextField extends Component {
    static template = "my_widget_module.MyTextField";

    static props = {
        ...standardFieldProps,
    };

    static supportedTypes = ["char"];

    onInput(ev) {
        this.props.record.update({
            [this.props.name]: ev.target.value,
        });
    }
}

registry.category("fields").add("my_text_field", {
    component: MyTextField,
});