/** @odoo-module **/
import { Interaction } from "@web/public/interaction";
import { registry } from "@web/core/registry";
import { rpc } from "@web/core/network/rpc";

export class ChangeSubVehicle extends Interaction {
    static selector = ".change_sub_vehicle";

    async start() {
        await this.onChangeCustomer();
    }

    async onChangeCustomer() {
        const customerInput = this.el.querySelector('input[name="customer"]');
        const select = this.el.querySelector("#vehicle_change");
        if (!customerInput || !select) {
            return;
        }
        const result = await this.waitFor(
            rpc("/online/choose/vehicle", { customer_id: customerInput.value })
        );
        select.replaceChildren(
            ...result.map(([id, name]) => new Option(name, id))
        );
    }
}

registry
    .category("public.interactions")
    .add("vehicle_subscription.change_sub_vehicle", ChangeSubVehicle);

