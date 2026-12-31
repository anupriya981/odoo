/** @odoo-module **/
import { Component, onWillStart, useState, onWillUpdateProps, onMounted, useEffect, useRef, onWillUnmount } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class CollectionDashboard extends Component {
    static template = "sitebox_storage_reporting.CollectionDashboard";

    setup() {
        this.orm = useService("orm");
        this.chartRef = useRef("chartContainer");
        this.chart = null;

        this.state = useState({
            data: [],
        });

        this.onResize = () => { if (this.chart) this.chart.resize(); };

        onWillStart(async () => {
            await this.loadData(this.props.selected_customers, this.props.selected_salespersons);
        });

        onMounted(() => {
            this.renderChart();
            window.addEventListener("resize", this.onResize);
        });

        onWillUnmount(() => {
            window.removeEventListener("resize", this.onResize);
            if (this.chart) this.chart.dispose();
        });

        useEffect(() => {
            this.renderChart();
        }, () => [this.state.data]);

        onWillUpdateProps(async (nextProps) => {
            await this.loadData(nextProps.selected_customers, nextProps.selected_salespersons);
        });
    }

    getLevelOption() {
        return [
            {
                // Level 0: The Customer level
                itemStyle: {
                    borderWidth: 4,
                    borderColor: '#fff',
                    gapWidth: 4
                },
                upperLabel: {
                    show: true,
                    height: 25,
                    color: '#fff',
                    backgroundColor: '#333',
                    padding: [0, 5]
                }
            },
            {
                // Level 1: The Aging Buckets (30, 60, 90, etc.)
                // This level uses saturation to distinguish the internal blocks
                colorSaturation: [0.3, 0.6],
                itemStyle: {
                    borderWidth: 1,
                    borderColor: '#fff',
                    gapWidth: 1
                },
                label: {
                    show: true,
                    formatter: '{b}\n{c}'
                }
            }
        ];
    }

    renderChart() {
        if (!this.chartRef.el || !window.echarts || this.state.data.length === 0) return;

        if (!this.chart) {
            this.chart = window.echarts.init(this.chartRef.el);
        }

        // Professional Color Palette for Customers
        const colors = [
            '#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de',
            '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc', '#2f4554'
        ];

        const treemapData = this.state.data.map((rec, index) => {
            const children = [];

            // Build inner nodes (Aging Buckets)
            // Note: We don't hardcode colors here; levels saturation will handle it
            if (rec.current_due > 0) children.push({ name: 'Current', value: rec.current_due });
            if (rec.overdue_30_days > 0) children.push({ name: '1-30 Days', value: rec.overdue_30_days });
            if (rec.overdue_60_days > 0) children.push({ name: '31-60 Days', value: rec.overdue_60_days });
            if (rec.overdue_90_days > 0) children.push({ name: '61-90 Days', value: rec.overdue_90_days });
            if (rec.overdue_120_days > 0) children.push({ name: '91-120 Days', value: rec.overdue_120_days });
            if (rec.overdue_120_plus_days > 0) children.push({ name: '120+ Days', value: rec.overdue_120_plus_days });

            return {
                name: rec.customer_name,
                value: rec.total_due,
                children: children,
                itemStyle: {
                    color: colors[index % colors.length] // Assign unique color per customer
                }
            };
        });

        const option = {
            tooltip: {
                formatter: (info) => {
                    const symbol = this.state.data[0]?.currency_symbol || '$';
                    const treePathInfo = info.treePathInfo;
                    const path = treePathInfo.slice(1).map(item => item.name).join(' > ');
                    return `<b>${path}</b><br/>Amount: ${this.formatCurrency(info.value, symbol)}`;
                }
            },
            series: [{
                name: 'Customer Aging',
                type: 'treemap',
                data: treemapData,
                breadcrumb: { show: false },
                levels: this.getLevelOption(),
                itemStyle: {
                    borderColor: '#fff'
                }
            }]
        };

        this.chart.setOption(option, true);
    }

    formatCurrency(value, symbol = '$') {
        const val = parseFloat(value || 0);
        return symbol + " " + val.toLocaleString(undefined, {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        });
    }

    async loadData(customerIds, salespersonIds) {
        try {
            const result = await this.orm.call(
                "res.partner",
                "get_aged_receivable_data",
                [],
                {
                    customer_ids: customerIds || [],
                    salesperson_ids: salespersonIds || []
                }
            );
            this.state.data = Array.isArray(result) ? result : [];

            // Calculate Totals
            this.state.totals = {
                current: 0,
                overdue_30: 0,
                overdue_60: 0,
                overdue_90: 0,
                overdue_120: 0,
                overdue_120_plus: 0,
                total: 0,
                symbol: this.state.data.length > 0 ? this.state.data[0].currency_symbol : '$'
            };

            this.state.data.forEach(rec => {
                this.state.totals.current += rec.current_due || 0;
                this.state.totals.overdue_30 += rec.overdue_30_days || 0;
                this.state.totals.overdue_60 += rec.overdue_60_days || 0;
                this.state.totals.overdue_90 += rec.overdue_90_days || 0;
                this.state.totals.overdue_120 += rec.overdue_120_days || 0;
                this.state.totals.overdue_120_plus += rec.overdue_120_plus_days || 0;
                this.state.totals.total += rec.total_due || 0;
            });

        } catch (error) {
            console.error("Aged Receivable Load Error:", error);
            this.state.data = [];
        }
    }
}