/** @odoo-module **/

import { Component, useRef, onMounted, useState, onWillStart } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class SalesGraph extends Component {
    static template = "rgds_executive_summary.SalesGraph";

    setup() {
        this.canvasRef = useRef("canvas");
        this.orm = useService("orm");

        this.chart = null;

        this.state = useState({
            data: [],
            fromDate: null,
            toDate: null,
        });

         onWillStart(async () => {
            await this.renderChart();
        });
    }
    async renderChart() {
        try {
            const result = await this.orm.call(
                "sale.order",
                "get_rgds_executive_summary",
                [],
            );

            this.state.data = result || [];



            const ytp_graph_result = await this.orm.call(
            "sale.order", "get_combined_ytp_graph", [],
              {
                    from_date: this.state.fromDate,
                    to_date: this.state.toDate,
                }
            )

            if (!ytp_graph_result || !Array.isArray(ytp_graph_result)) {
                console.warn("Invalid ytp graph result data:");
                return;
            }

            const canvas = this.canvasRef.el;
            if (!canvas) return;

            const ctx = canvas.getContext('2d');

            if (this.chart) {
                this.chart.destroy();
            }

           const labels = ytp_graph_result.map(r => r.month?.trim());
            const salesData = ytp_graph_result.map(r => r.total_sales || 0);
            const projectionData = ytp_graph_result.map(r => r.total_projection || 0);

            this.chart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: [
                        {
                            label: 'Sales',
                            data: salesData,
                            borderColor: '#4e73df',
                            backgroundColor: 'rgba(78, 115, 223, 0.1)',
                            borderWidth: 2,
                            tension: 0.3,
                            fill: true
                        },
                        {
                            label: 'Projection',
                            data: projectionData,
                            borderColor: '#1cc88a',
                            backgroundColor: 'rgba(28, 200, 138, 0.1)',
                            borderDash: [5, 5],
                            borderWidth: 2,
                            tension: 0.3,
                            fill: true
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: true,
                            position: 'top',
                        },
                        tooltip: {
                            mode: 'index',
                            intersect: false,
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                callback: function(value) {
                                    return '$' + value.toLocaleString();
                                }
                            }
                        }
                    }
                }
            });
        } catch (error) {
            console.error("Error loading executive summary:", error);
        }
    }
    applyFilter() {
        this.renderChart();
    }

    formatCurrency(value) {
        if (!value) return "0.00";
        return parseFloat(value).toLocaleString("en-US", {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2,
        });
    }
}