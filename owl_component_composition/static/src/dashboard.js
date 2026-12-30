/** @odoo-module **/

import { Component, xml } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { WelcomeMessage } from "./welcome_message";
import { UserCard } from "./user_card";

export class Dashboard extends Component {
    static components = { WelcomeMessage, UserCard };
    static template = xml`
        <div class="o_action_manager container-fluid py-4">
            <div class="bg-white p-4 rounded shadow-sm">
                <h2>Dashboard</h2>
                <WelcomeMessage />
                <UserCard name="'John Doe'"/>
            </div>
        </div>
    `;
}

// Register the component as a Client Action
registry.category("actions").add("owl.dashboard_action", Dashboard);
