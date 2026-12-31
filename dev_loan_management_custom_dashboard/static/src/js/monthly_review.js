/** @odoo-module **/
import { Component, onMounted, useRef, useState, onWillStart, onWillUpdateProps, useEffect} from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
export class MonthlyReview extends Component {
    static props = ["*"];
    static defaultprops = {}
    setup() {
        this.graphRef = useRef("graph_container"); // Reference for the graph div
        this.leadGraphRef = useRef("industry_graph_container"); // Reference for the graph div
        this.orm = useService("orm");
        this.state = useState({
            data: {},
            'lease': ""
         });
        onWillStart(async () => {
            await this.fetch_monthly_review_data(this.props);
        });
        onWillUpdateProps(async (props) => {
            this.state.data = {};
            this.state.lease = ''
            await this.fetch_monthly_review_data(props);
            await this.render_monthly_due_stack_graph(); // Re-render the graph
            await this.render_remaining_balance_industry();
        });

        onMounted(async () => {
            await this.render_monthly_due_stack_graph();
            await this.render_remaining_balance_industry();
        });

        useEffect(
            () => {
                this.fetch_monthly_review_data(this.props);
                this.render_monthly_due_stack_graph();
                this.render_remaining_balance_industry();
            },
            () => [this.state.lease]
        );
    }

    async fetch_monthly_review_data(props) {
        const data = await this.orm.call("dev.loan.loan", "fetch_load_data", [], {
            partner: props.partner,
            page: props.page,
            lease: this.state.lease,
        });
        this.state.data = data;
    }

    async render_monthly_due_stack_graph() {
        const chartDom = this.graphRef.el;
        const myChart = echarts.init(chartDom);
        // Clear the previous chart
        myChart.clear();
        const rawData = [
            this.state.data.monthly_due_graph // [10 Days, 30 Days, 60 Days, 90 Days, 120 Days]
        ];
        const xAxisLabels = ["Monthly Due"]; // Only one label for the single bar
        const totalData = rawData[0]; // Flattened array as we have only one row
        const series = totalData.map((value, index) => ({
            name: ["10 Days", "30 Days", "60 Days", "90 Days", "120 Days"][index], // Dynamically assign names
            type: "bar",
            stack: "total",
            barWidth: "60%",
            label: {
                show: true,
                formatter: (params) => Math.round(params.value),
            },
            data: [value] // Each category value will be stacked in the single column
        }));
        const totalValue = totalData.reduce((acc, value) => acc + value, 0);
        const buffer = totalValue * 0.1;
        const dynamicMax = totalValue + buffer;
        const interval = Math.ceil(dynamicMax / 5);
        const option = {
            legend: {
                selectedMode: false
            },
            grid: {
                left: 100,
                right: 100,
                top: 50,
                bottom: 50
            },
            yAxis: {
                type: "value",
                min: 0,
                max: dynamicMax,
                interval: interval,
            },
            xAxis: {
                type: "category",
                data: xAxisLabels
            },
            series
        };
        myChart.setOption(option);
    }

    async render_remaining_balance_industry() {
        const chartDom = this.leadGraphRef.el;
        const myChart = echarts.init(chartDom);
        myChart.clear();
        var option;
         option = {
          tooltip: {
            trigger: 'axis',
            axisPointer: {
              type: 'shadow'
            }
          },
          grid: {
            left: '3%',
            right: '4%',
            bottom: '10%', // increase bottom margin for rotated labels
            containLabel: true
          },
          dataZoom: [
            {
              type: 'slider',
              show: true,
              xAxisIndex: 0,
              start: 0,
              end: 100
            }
          ],
          xAxis: [
            {
              type: 'category',
              data: this.state.data?.industry_name,
              axisTick: {
                alignWithLabel: true
              },
              axisLabel: {
                rotate: 45,
                interval: 0
              }
            }
          ],
          yAxis: [
            {
              type: 'value'
            }
          ],
          series: [
            {
              name: 'Direct',
              type: 'bar',
              barWidth: '60%',
              data: this.state.data?.remaining_balance_industry
            }
          ]
        };
        option && myChart.setOption(option);
    }

    async fetch_lease_payment(val,e){
        e.state.lease = val
    }
}
MonthlyReview.template = "dev_loan_management_custom_dashboard.monthly_review";
