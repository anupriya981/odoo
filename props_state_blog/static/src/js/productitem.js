import { Component, useState } from "@odoo/owl";

export class ProductItem extends Component {
   static template = "props_state_blog.ProductItem";


   static props = {
       name: String,
       price: Number,
   };
  setup() {
      this.state = useState({
          qty: 1,
      });
  }
  increaseQty() {
   this.state.qty++;
  }
  decreaseQty() {
      if (this.state.qty > 1) {
          this.state.qty--;
      }
  }
}

