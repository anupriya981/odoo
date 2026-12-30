/** @odoo-module **/

import { Component, xml } from "@odoo/owl";

export class UserCard extends Component {
    static props = ["name"];
    static template = xml`
        <div class="card mt-3" style="max-width: 300px;">
            <div class="card-body">
                <h5 class="card-title text-primary">User Card</h5>
                <p class="card-text">
                    <strong>Name: </strong>
                    <span t-esc="props.name"/>
                </p>
            </div>
        </div>
    `;
}
