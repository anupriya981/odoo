/** @odoo-module **/

import { Interaction } from "@web/public/interaction";
import { registry } from "@web/core/registry";

export class Request extends Interaction {
    static selector = ".submit_boolean_on";
}

registry
    .category("public.interactions")
    .add("vehicle_subscription.request", Request);

