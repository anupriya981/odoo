import { registry } from "@web/core/registry";
import { Interaction } from "@web/public/interaction";
export class DemoInteractionClass extends Interaction {
   static selector = ".show_sale_order";
   setup() {
   }
   async willStart() {
       this.sale_order = await this.services.orm.searchRead(
           "sale.order",
           [],
           ["id", "name", "amount_total", "state"],
           { limit: 10 }
       );
   }


   start() {
       this.renderAt("orm_interaction_demo.sale_order_template", {
           orders: this.sale_order,
       }, this.el.querySelector(".main_section"));
   }
}
registry.category("public.interactions").add("orm_interaction_demo.unique_interaction_name", DemoInteractionClass);
