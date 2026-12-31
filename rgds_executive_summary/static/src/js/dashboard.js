/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { SalesGraph } from "./sales_graph";
import { RevenueGraph } from "./revenue_graph";
import { InventoryDemandGraph } from "./inventory_demand_graph";

export class ExecutiveSummary extends Component {
    static template = "rgds_executive_summary.RGDSExecutiveSummary";
    static components = { SalesGraph, RevenueGraph, InventoryDemandGraph };

    setup() {
        this.orm = useService("orm");
        this.state = useState({
            selectedGraph: 'sales', // Default to sales
            pipelineTable: [],
        });

        onWillStart(async () => {
            await this.loadPipelineData();
        });
    }

    async loadPipelineData() {
        try {
            const result = await this.orm.call(
                "sale.order",
                "get_rgds_executive_summary",
                [],
                {}
            );
            this.state.pipelineTable = result.pipeline_table || [];
        } catch (error) {
            console.error("Error loading pipeline data:", error);
            this.state.pipelineTable = [];
        }
    }

    selectSales() {
        this.state.selectedGraph = 'sales';
    }

    selectRevenue() {
        this.state.selectedGraph = 'revenue';
    }

    selectProfit() {
        this.state.selectedGraph = 'profit';
    }

    formatCurrency(value) {
        if (!value) return "0.00";
        return parseFloat(value).toLocaleString("en-US", {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2,
        });
    }
}

registry.category("actions").add(
    "rgds_executive_summary",
    ExecutiveSummary
);