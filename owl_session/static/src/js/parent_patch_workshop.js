import { patch } from "@web/core/utils/patch";
import { Parent } from "./parent_workshop";


patch(Parent.prototype, {
    setup(){
        super.setup();
        this.counter = 20
        this.state.counter =20
    },
    decrement(){
        this.counter--;
        this.state.counter--;
    }

});