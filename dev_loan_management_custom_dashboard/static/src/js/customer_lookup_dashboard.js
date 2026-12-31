/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Many2XAutocomplete } from "@web/views/fields/relational_utils";
import { Component, useState, useEffect,  } from  "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { CustomerLookup } from './customer_lookup'
import { CustomerAgingReport } from './customer_aging_report'
import { LeaseTimeline } from './lease_timeline'
import { MarketPenetration } from './market_penetration'
import { MonthlyReview } from './monthly_review'
export class customerLookupDashboard extends Component {
    static components = {Many2XAutocomplete,CustomerLookup,CustomerAgingReport,LeaseTimeline,MarketPenetration,MonthlyReview}
    setup(){
        this.orm = useService("orm");
        this.state = useState({
            partner: {},
            past_due_payments: {},
            page: "leasing_lookup"
        })
        useEffect(
            () => {
                this.fetchPastDuePayments()
            },
            () => [this.state.partner]
        );
    };

    async fetchPastDuePayments() {
        const past_due_payments = await this.orm.call("dev.loan.loan", "fetch_past_due_payments", [], {
            partner: this.state.partner,
            page: "leasing_lookup"
        });
        this.state.past_due_payments = past_due_payments
    }

    getDomain () {
        return [['is_allow_loan', '=', true], ['parent_id','=',false]]
    }

    updatePartner (value) {
        this.state.partner = {...value[0]}
    }

    get value() {
        return this.state.partner?.display_name || 'Search...'
    }

    dashboard_page(val,e){
        e.state.page = val
    }
}
customerLookupDashboard.template = "dev_loan_management_custom_dashboard.customer_lookup_dashboard";
registry.category("actions").add("dev_loan_management_custom_dashboard.customerLookupDashboard", customerLookupDashboard);
