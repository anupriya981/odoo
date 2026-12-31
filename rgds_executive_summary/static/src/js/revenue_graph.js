/** @odoo-module **/

import { Component, useRef, onMounted } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class RevenueGraph extends Component {
    static template = "rgds_executive_summary.RevenueGraph";

    setup() {
        this.canvas1 = useRef("canvas1");
        this.canvas2 = useRef("canvas2");
        this.orm = useService("orm");

        this.chart1 = null;
        this.chart2 = null;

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

                        ctx.save();
                        ctx.font = "12px sans-serif";
                        ctx.fillStyle = "#000";
                        ctx.textAlign = "center";

                        const label = (value / 1000000).toFixed(1) + "M";
                        ctx.fillText(label, bar.x, bar.y - 5);
                    });
                });
            }
        };
    }

    async renderChart() {
        try {
            const result = await this.orm.call(
                "sale.order",
                "get_commercial_pipeline_overview",
                [],
            );

            const projectionRaw = result.get_probability_values || [];

            const projectionLabels = projectionRaw.map(item => {
                const d = new Date(item.installation_date);
                return `${d.getMonth() + 1}/${d.getDate()}/${d.getFullYear()}`;
            });

            const projectionData = projectionRaw.map(item => item.total_sales_amount || 0);

            const pipelineRaw = result.get_pipeline_graph || [];

            const pipelineLabels = pipelineRaw.map(item => {
                const d = new Date(item.installation_date);
                return `${d.getMonth() + 1}/${d.getDate()}/${d.getFullYear()}`;
            });

            const pipelineData = pipelineRaw.map(item => item.total_sales_amount || 0);

            if (this.chart1) this.chart1.destroy();
            if (this.chart2) this.chart2.destroy();

            const ctx1 = this.canvas1.el.getContext("2d");

            this.chart1 = new Chart(ctx1, {
                type: "bar",
                data: {
                    labels: projectionLabels,
                    datasets: [{
                        data: projectionData,
                        backgroundColor: "#2E86DE"
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        title: {
                            display: true,
                            text: "Projections (50% or greater)"
                        },
                        legend: { display: false },
                        tooltip: {
                            callbacks: {
                                label: (ctx) => "$" + ctx.raw.toLocaleString()
                            }
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                callback: val => (val / 1000000) + "M"
                            }
                        },
                        x: {
                            ticks: {
                                maxRotation: 45,
                                minRotation: 45
                            }
                        }
                    }
                },
                plugins: [this.valueLabelPlugin()]
            });

            const ctx2 = this.canvas2.el.getContext("2d");

            this.chart2 = new Chart(ctx2, {
                type: "bar",
                data: {
                    labels: pipelineLabels,
                    datasets: [{
                        data: pipelineData,
                        backgroundColor: "#2E86DE"
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        title: {
                            display: true,
                            text: "Complete Pipeline"
                        },
                        legend: { display: false },
                        tooltip: {
                            callbacks: {
                                label: (ctx) => "$" + ctx.raw.toLocaleString()
                            }
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                callback: val => (val / 1000000) + "M"
                            }
                        },
                        x: {
                            ticks: {
                                maxRotation: 45,
                                minRotation: 45
                            }
                        }
                    }
                },
                plugins: [this.valueLabelPlugin()]
            });

        } catch (error) {
            console.error("Error rendering charts:", error);
        }
    }

    // formatCurrency(value) {
    //     if (!value) return "0.00";
    //     return parseFloat(value).toLocaleString("en-US", {
    //         minimumFractionDigits: 2,
    //         maximumFractionDigits: 2,
    //     });
    // }
}