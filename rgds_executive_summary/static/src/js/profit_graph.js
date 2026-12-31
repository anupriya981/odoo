// /** @odoo-module **/
//
// import { Component, useRef, useState, onWillStart } from "@odoo/owl";
// import { useService } from "@web/core/utils/hooks";
//
// export class ProfitGraph extends Component {
//     static template = "rgds_executive_summary.ProfitGraph";
//
//     setup() {
//         this.canvasRef = useRef("canvas");
//         this.orm = useService("orm");
//
//         this.chart = null; // ✅ important
//
//         this.state = useState({
//             data: [],
//         });
//
//         onWillStart(async () => {
//             await this.renderChart();
//         });
//     }
//
//     async renderChart() {
//         try {
//             const result = await this.orm.call(
//                 "sale.order",
//                 "get_rgds_executive_summary",
//                 [],
//                 {}
//             );
//             console.log("Profit data:", result)
//             this.state.data = result || {};
//
//             const canvas = this.canvasRef.el;
//             if (!canvas) return;
//
//             const ctx = canvas.getContext('2d');
//
//             if (this.chart) {
//                 this.chart.destroy();
//             }
//
//             const q1 = result?.["Q1_Profit"] || 12000;
//             const q2 = result?.["Q2_Profit"] || 18000;
//             const q3 = result?.["Q3_Profit"] || 22000;
//             const q4 = result?.["Q4_Profit"] || 25000;
//
//             this.chart = new Chart(ctx, {
//                 type: 'line',
//                 data: {
//                     labels: ['Q1', 'Q2', 'Q3', 'Q4'],
//                     datasets: [{
//                         label: 'Profit ($)',
//                         data: [q1, q2, q3, q4],
//                         borderColor: 'rgb(255, 99, 132)',
//                         backgroundColor: 'rgba(255, 99, 132, 0.2)',
//                         tension: 0.1,
//                         fill: true,
//                         pointBackgroundColor: 'rgb(255, 99, 132)',
//                         pointBorderColor: '#fff',
//                         pointHoverBackgroundColor: '#fff',
//                         pointHoverBorderColor: 'rgb(255, 99, 132)',
//                         pointRadius: 5,
//                         pointHoverRadius: 7
//                     }]
//                 },
//                 options: {
//                     responsive: true,
//                     maintainAspectRatio: false,
//                     plugins: {
//                         title: {
//                             display: true,
//                             text: 'Quarterly Profit Trend'
//                         },
//                         legend: {
//                             display: true,
//                             position: 'top'
//                         }
//                     },
//                     scales: {
//                         y: {
//                             beginAtZero: true,
//                             ticks: {
//                                 callback: function(value, index, values) {
//                                     return '$' + value.toLocaleString();
//                                 }
//                             }
//                         }
//                     },
//                     interaction: {
//                         intersect: false,
//                         mode: 'index'
//                     },
//                     elements: {
//                         line: {
//                             borderWidth: 3
//                         }
//                     }
//                 }
//             });
//
//         } catch (error) {
//             console.error("Error loading profit data:", error);
//         }
//     }
//
//     formatCurrency(value) {
//         if (!value) return "0.00";
//         return parseFloat(value).toLocaleString("en-US", {
//             minimumFractionDigits: 2,
//             maximumFractionDigits: 2,
//         });
//     }
// }
