/** @odoo-module **/
import { registry } from "@web/core/registry";
import { Component } from "@odoo/owl";
import { TaskList } from "./components/task_list";

export class TaskManagerApp extends Component {
    static template = "my_module.TaskManagerApp";
    static components = { TaskList };
}

registry.category("actions").add("task_manager_app", TaskManagerApp);