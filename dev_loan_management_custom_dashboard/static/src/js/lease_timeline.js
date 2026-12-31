/** @odoo-module **/
import { Component, onMounted, useRef, useState, onWillUpdateProps } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class LeaseTimeline extends Component {
    setup() {
        this.orm = useService("orm");
        this.chartRef = useRef("root");
        this.state = useState({
            lease_data: {
                lease_names: [],
                lease_data: [],
            },
        });

        onMounted(() => {
            this.renderGanttChart(this.props);
        });

        onWillUpdateProps(async (props) => {
            await this.renderGanttChart(props);
        });
    }

    async renderGanttChart(props) {
        if (!window.echarts) {
            console.error("ECharts library not loaded!");
            return;
        }

        const chartElement = this.chartRef.el;

        // Dynamic height based on number of leases
        const itemHeight = 80;
        const totalHeight = Math.max(this.state.lease_data?.lease_names?.length || 10, 5) * itemHeight;
        chartElement.style.height = `${totalHeight}px`;

        const myChart = echarts.init(chartElement);

        const data = await this.orm.call("dev.loan.loan", "fetch_load_data", [], {
            partner: props.partner,
            page: props.page,
        });

        if (!data || !data.lease_names || !data.lease_data) {
            console.error("Invalid lease data format!", data);
            return;
        }

        this.state.lease_data = data;
        console.log('this.state.lease_data',this.state.lease_data)
        const currentTimestamp = new Date().getTime();

        const option = {
            title: { text: "Customer Lease Timeline", left: "center" },
            tooltip: {
                trigger: "item",
                formatter: (params) => {
                    const lease = params.data;
                    return `
                        <b>Lease:</b> ${lease.value[0] || "N/A"}<br/>
                        <b>Start:</b> ${new Date(lease.value[1]).toLocaleDateString()}<br/>
                        <b>End:</b> ${new Date(lease.value[2]).toLocaleDateString()}
                    `;
                },
            },
            grid: {
                containLabel: true,
                left: "20%",
                right: "10%",
                top: "10%",
                bottom: "80px", // Extra bottom space
            },
            dataZoom: [
                { type: "slider", xAxisIndex: 0, show: true },
                { type: "slider", yAxisIndex: 0, show: true, right: 10, top: 60, bottom: 20 },
            ],
            xAxis: {
                type: "time",
                position: "top",
                axisLabel: { formatter: "{yyyy}" },
                splitNumber: 6,
            },
            yAxis: {
                type: "category",
                data: this.state.lease_data.lease_names,
            },
            series: [
                {
                    type: "custom",
                    renderItem: (params, api) => {
                        const yIndex = api.value(0);
                        const start = api.coord([api.value(1), yIndex]);
                        const end = api.coord([api.value(2), yIndex]);
                        const height = 40;

                        return {
                            type: "group",
                            children: [
                                {
                                    type: "rect",
                                    shape: {
                                        x: start[0],
                                        y: start[1] - height / 2,
                                        width: end[0] - start[0],
                                        height: height,
                                    },
                                    style: api.style(), // default coloring
                                },
                                {
                                    type: "text",
                                    style: {
                                        x: (start[0] + end[0]) / 2,
                                        y: start[1],
                                        text: this.state.lease_data.lease_names[yIndex],
                                        textAlign: "center",
                                        textVerticalAlign: "middle",
                                        fontSize: 13,
                                        fontWeight: "bold",
                                        fill: "#fff",
                                    },
                                },
                            ],
                        };
                    },
                    encode: { x: [1, 2], y: 0 },
                    data: this.state.lease_data.lease_data.map((item) => {
                        return {
                            value: item,
                            name: this.state.lease_data.lease_names[item[0]] || "N/A",
                        };
                    }),
                    markLine: {
                        symbol: "none",
                        lineStyle: { color: "red", type: "dashed", width: 1 },
                        data: [{ xAxis: currentTimestamp }],
                        label: {
                            show: true,
                            formatter: "Today",
                            position: "insideEndTop",
                            color: "red",
                            fontWeight: "bold",
                        },
                    },
                },
            ],
        };

        myChart.setOption(option);

        setTimeout(() => {
            myChart.resize();
        }, 100);
    }
}

LeaseTimeline.template = "dev_loan_management_custom_dashboard.lesingTimeLine";
