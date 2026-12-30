/** @odoo-module **/
import { Component } from "@odoo/owl";

export class TaskItem extends Component {
    static template = "my_module.TaskItem";
    static props = {
        task: Object,
        onDelete: Function,
    };
}