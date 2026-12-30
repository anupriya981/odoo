/** @odoo-module **/
import { Component, useState } from "@odoo/owl";
import { Child } from "@owl_session/js/child";
import { registry } from "@web/core/registry";

export class Parent extends Component {
    static template = "owl_session.Parent_new";
    static components = { Child };

    setup() {
        this.state = useState({
            name: "Owl Developer"
        });
    }
    incrementSalary() {
        this.state.salary += 500;
    }



 }
registry.category("actions").add("parent_new_tag", Parent);

