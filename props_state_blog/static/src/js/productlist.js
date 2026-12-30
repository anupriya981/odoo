import { Component } from "@odoo/owl";
import { ProductItem } from "./productitem";
import { registry } from "@web/core/registry";
export class ProductList extends Component {
   static template = "props_state_blog.ProductList";
   static components = { ProductItem };
}
registry.category("actions").add("estate.ProductListAction", ProductList);