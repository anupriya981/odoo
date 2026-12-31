/** @odoo-module **/
import { registry } from "@web/core/registry";
import { Component, useState, useEffect, onWillStart, onWillUpdateProps } from  "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class CustomerLookup extends Component {
    static props = ["*"];
    static defaultprops = {

    }
    setup(){
        this.orm = useService("orm");
        this.state = useState({
            'data' : {},
            'lease': ""
        })
        useEffect(
            () => {
                this.loadData(this.props)
            },
            () => [this.state.lease]
        );
        onWillStart(async () => {
            await this.loadData(this.props)
        })
        onWillUpdateProps(async(props) => {
            await this.loadData(props)
            this.state.lease = ''
        })
    }

    async loadData(props){
        const data = await this.orm.call("dev.loan.loan", "fetch_load_data", [], {
            partner: props.partner,
            page: props.page,
            lease: this.state.lease
        });
        this.state.data = data
    }
    async fetch_lease_payment(val,e){
        e.state.lease = val
    }
 }
CustomerLookup.template = "dev_loan_management_custom_dashboard.customerLookup";
