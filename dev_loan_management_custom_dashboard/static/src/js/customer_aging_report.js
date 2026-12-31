/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, useState, onMounted, useRef, onWillStart, onWillUpdateProps } from  "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class CustomerAgingReport extends Component {
    static props = ["*"];
    static defaultprops = {

    }
    setup(){
        this.root = useRef('root')
        this.orm = useService("orm");
        this.state = useState({
            accounts: {},
            treemap_graph :{},
        })
        onMounted(async () => {
            await this.past_due_amount_graph()
        })
        onWillStart(async () => {
            await this.loadAccounts(this.props)
        })
         onWillUpdateProps(async(props) => {
            await this.loadAccounts(props)
            await this.past_due_amount_graph()
        })
    }

    async loadAccounts(props) {
        const accounts = await this.orm.call("dev.loan.loan", "fetch_load_data", [], {
            partner: props.partner,
            page: props.page
        });
        this.state.accounts = accounts
        this.state.treemap_graph = accounts.past_due_by_customer_graph
    }

    async past_due_amount_graph() {

        var chartDom = this.root.el;
        var myChart = echarts.init(chartDom);
        console.log('my Chart',chartDom)
        var option;
        option = {
            series: [
                {
                  type: 'treemap',
                  data: this.state.treemap_graph,
                  breadcrumb: {
                       show:false
                  },
                }
            ]
        };
        option && myChart.setOption(option);

    }
   }
CustomerAgingReport.template = "dev_loan_management_custom_dashboard.customerAgingReport";
