/** @odoo-module **/

import { Component, useRef, onMounted } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class InventoryDemandGraph extends Component {
    static template = "rgds_executive_summary.InventoryDemandGraph";

    setup() {
        this.canvasRef = useRef("canvas");
        this.orm = useService("orm");
        this.chart = null;

        onMounted(async () => {
            await this.renderChart();
        });
    }

    valueLabelPlugin() {
        return {
            id: 'valueLabel',
            afterDatasetsDraw(chart) {
                const { ctx } = chart;
                chart.data.datasets.forEach((dataset, i) => {
                    const meta = chart.getDatasetMeta(i);
                    meta.data.forEach((bar, index) => {
                        const value = dataset.data[index];
                        if (value === 0 || value === null) return;
                        ctx.save();
                        ctx.font = "bold 10px sans-serif";
                        ctx.fillStyle = "#000";
                        ctx.textAlign = "center";
                        ctx.fillText(value, bar.x, bar.y - 4);
                        ctx.restore();
                    });
                });
            }
        };
    }

    async renderChart() {
        try {
            const result = await this.orm.call(
                "sale.order",
                "get_profit_overview",
                [],
            );

            const raw = result || [];

            const labels = raw.map(item => item.product_name);
            const inventoryData = raw.map(item => item.demand_qty || 0);
            const demandData = raw.map(item => item.available_qty || 0);

            if (this.chart) this.chart.destroy();

            const ctx = this.canvasRef.el.getContext("2d");

            // Dynamically size canvas width based on number of bars
            const barWidth = 30;
            const minWidth = 800;
            const computedWidth = Math.max(minWidth, labels.length * barWidth * 2 + 100);
            this.canvasRef.el.style.width = computedWidth + "px";

            this.chart = new Chart(ctx, {
                type: "bar",
                data: {
                    labels,
                    datasets: [
                        {
                            label: "Inventory",
                            data: inventoryData,
                            backgroundColor: "#28a745",
                            barPercentage: 0.8,
                            categoryPercentage: 0.7,
                            minBarLength: 4,
                        },
                        {
                            label: "Demand",
                            data: demandData,
                            backgroundColor: "#dc3545",
                            barPercentage: 0.8,
                            categoryPercentage: 0.7,
                            minBarLength: 4,
                        }
                    ]
                },
                options: {
                    responsive: false,
                    maintainAspectRatio: false,
                    plugins: {
                        title: {
                            display: true,
                            text: "Residential Available Inventory vs Demand",
                            font: {
                                size: 16,
                                weight: "bold",
                            },
                            padding: { bottom: 16 },
                            decoration: "underline",
                        },
                        legend: {
                            display: true,
                            position: "bottom",
                            labels: {
                                usePointStyle: true,
                                pointStyle: "circle",
                            }
                        },
                        tooltip: {
                            callbacks: {
                                label: (ctx) => `${ctx.dataset.label}: ${ctx.raw}`
                            }
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                stepSize: 50,
                            },
                            grid: {
                                color: "#e0e0e0"
                            }
                        },
                        x: {
                            ticks: {
                                maxRotation: 45,
                                minRotation: 45,
                                font: { size: 10 },
                            },
                            grid: { display: false }
                        }
                    }
                },
                plugins: [this.valueLabelPlugin()]
            });

        } catch (error) {
            console.error("Error rendering inventory/demand chart:", error);
        }
    }
}