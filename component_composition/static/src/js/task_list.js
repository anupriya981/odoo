/** @odoo-module **/
import { Component, useState } from "@odoo/owl";
import { TaskItem } from "./task_item";

export class TaskList extends Component {
    static template = "my_module.TaskList";
    static components = { TaskItem };

    setup() {
        this.state = useState({
            tasks: [
                { id: 1, name: "Learn Odoo 19" },
                { id: 2, name: "Build Components" },
                { id: 3, name: "Test Application" }
            ],
            newTaskName: ""
        });
    }

    addTask() {
        if (this.state.newTaskName.trim()) {
            const newTask = {
                id: Date.now(),
                name: this.state.newTaskName
            };
            this.state.tasks.push(newTask);
            this.state.newTaskName = "";
        }
    }

    deleteTask(taskId) {
        const index = this.state.tasks.findIndex(t => t.id === taskId);
        if (index > -1) {
            this.state.tasks.splice(index, 1);
        }
    }

    onInputChange(ev) {
        this.state.newTaskName = ev.target.value;
    }
}