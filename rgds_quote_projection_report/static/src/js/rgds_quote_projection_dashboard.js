/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, useState, onWillStart, useEffect, useRef } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
//import * as echarts from "echarts";

export class rgdsQuoteProjectionDashboard extends Component {
    static template = "rgds_quote_projection_report.rgds_quote_projection_dashboard";
    static props = { "*": true };

    setup() {
        this.orm = useService("orm");
        // this.companyService = useService("company");

        this.chartRef = useRef("pipelineChart");
        this.chart = null;

        this.allowedCompanies = [
            "RedGuard Diversified Structures",
            "Survive-A-Storm",
            "Extreme Storm Shelters",
            "Matador Structures",
        ];

        this.state = useState({
            heading: "",
            tableData: [],
            loading: true,
        });

        // Initial Load
        onWillStart(() => {
            return this.refreshDashboard();
        });
    }

    async refreshDashboard() {
        // this.computeHeading();
        await this.loadTableData();
        this.renderChart();   // render chart after data loads
    }

    // computeHeading() {
    //     const currentCompany = this.companyService.currentCompany;
    //     const currentName = currentCompany?.name || "";
    //
    //     if (this.allowedCompanies.includes(currentName)) {
    //         this.state.heading = `${currentName} Pipeline Overview`;
    //     } else {
    //         this.state.heading =
    //             "RedGuard Diversified Structures Pipeline Overview";
    //     }
    // }

    async loadTableData() {
        this.state.loading = true;

        const result = await this.orm.call(
            "sale.order",
            "get_pipeline_data",
            []
        );

        this.state.tableData = result;
        this.state.loading = false;
    }

    renderChart() {
        if (!this.chartRef.el) return;

        if (this.chart) {
            this.chart.dispose();
        }

        this.chart = window.echarts.init(this.chartRef.el);

        const xData = this.state.tableData.map(
            row => row.req_install_date
        );

        const yData = this.state.tableData.map(
            row => row.projection_probability
        );

        const opportunityNames = this.state.tableData.map(
            row => row.opportunity_name
        );

        const option = {
            title: {
                text: "Projections (50% or greater)",
                left: "center",
                textStyle: {
                    fontSize: 16,
                    fontWeight: "bold"
                }
            },

            tooltip: {
                trigger: "axis",
                formatter: (params) => {
                    const index = params[0].dataIndex;
                    return `
                        <b>Opportunity:</b> ${opportunityNames[index]}<br/>
                        <b>Req. Install Date:</b> ${xData[index]}<br/>
                        <b>Projection:</b> ${yData[index]}%
                    `;
                }
            },

            grid: {
                top: 80,
                left: 50,
                right: 20,
                bottom: 60
            },

            xAxis: {
                type: "category",
                name: "Req. Install Date",
                nameLocation: "middle",
                nameGap: 50,
                data: xData,
                axisLabel: {
                    rotate: 40
                }
            },

            yAxis: {
                type: "value",
                name: "Projection %",
                max: 100
            },

            series: [
                {
                    data: yData,
                    type: "line",
                    smooth: true,
                    symbolSize: 8
                }
            ]
        };

        this.chart.setOption(option);
    }

}

registry.category("actions").add("rgds_quote_projection_report.rgdsQuoteProjectionDashboard",rgdsQuoteProjectionDashboard);
