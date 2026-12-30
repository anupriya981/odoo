/* @odoo-module */
import { Component, useEffect, useState, useRef,onWillStart,onMounted,onWillPatch } from "@odoo/owl";
import {registry} from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class Hooks extends Component {
   static template = 'owl_session.Hooks'

    setup(){
        this.orm = useService("orm");
        this.divRef = useRef("rootDiv")
        this.action = useService("action");
        this.state = useState({
           age: 50,
           data:  [
                   { id: 1, name: 'John Doe', age: 25 },
                   { id: 2, name: 'Jane Smith', age: 17 },
                   { id: 3, name: 'Alice Johnson', age: 30 },
                   { id: 4, name: 'Bob Brown', age: 16 },
                   { id: 5, name: 'Charlie Davis', age: 22 },
                 ],
           filteredData: [],
            orders: [],
       })

       useEffect(()=> {
           this.FilterData()
       }, ()=>[this.state.age,])

       onWillStart(async () => {
          this.divClick()
       });
//       onMounted(() => {
//           this.divClick()
//        });

//onwillpatch continuesly work
//        onWillPatch(() => {
//            this.divClick()
//        });



   }
    FilterData(){
       this.state.filteredData = this.state.data.filter(user => user.age <= this.state.age);
   }
    //add divclick new orm method to search sale order - then  add template also visible in ui
    async divClick(){
//        this.divRef.el.style.backgroundColor = 'blue'
        const orders = await this.orm.searchRead(
         "sale.order",
        [["state", "in", ["sale", "done"]]],
        ["name", "state","amount_total"],
        )

        console.log("Sale Orders:", orders);
        this.state.orders = orders;
    }

//    action to open sale order
    windowAction() {
    this.action.doAction({
        type: "ir.actions.act_window",
        res_model: "sale.order",
        views: [[false, "list"], [false, "form"]],
        view_mode: "list,form",
        target: "current",
        domain: [["state", "=", "sale"]],
    });
}

}

registry.category('actions').add('hooks_tag', Hooks);

