
import { Component} from "@odoo/owl";
import { Parent } from "./parent_workshop";
import { registry } from "@web/core/registry";


export class ExtendParent extends Parent {
//    static template = "owl_session.parent";

    increment(){
    this.counter += 10
    console.log(this.counter)
    this.state.StateCounter +=10
    }
}
registry.category("actions").add("parent_extend_tag", ExtendParent);
