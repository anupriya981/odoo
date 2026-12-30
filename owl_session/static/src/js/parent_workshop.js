
import { Component,useState, xml } from "@odoo/owl";
import { registry } from "@web/core/registry";

export class Parent extends Component {
    static template = "owl_session.parent";

    setup(){
        this.counter = 10
        this.state = useState({count:1})
    }
    increment(){
    this.counter++
    console.log(this.counter)
    this.state.count++
    }
}

registry.category("actions").add("parent_tag", Parent);
