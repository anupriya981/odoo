/** @odoo-module **/

import { Component, xml } from "@odoo/owl";

export class WelcomeMessage extends Component {
    static template = xml`
        <div class="alert alert-info mt-3">
            <h3>Welcome to Odoo 19</h3>
        </div>
    `;
}
