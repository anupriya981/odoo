import { Component } from "@odoo/owl";
import { Counter } from "../counter/counter";

export class Dashboard extends Component {
    static template = "component_composition.Dashboard";
    static components = { Counter };
}
