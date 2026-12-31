/** @odoo-module **/

import {
    Component,
    onMounted,
    onWillUnmount,
    onWillUpdateProps,
    useRef,
    useState,
} from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class ProductAvailability extends Component {
    static props = ["*"];
    static defaultProps = {};

    setup() {
        this.orm = useService("orm");

        // Chart refs
        this.barRef = useRef("chart");
        this.pieRef = useRef("pieChart");

        // Chart instances
        this.barChart = null;
        this.pieChart = null;

        // State for table + total
        this.state = useState({
            tableRows: [],
            totalUnits: 0,
        });

        this._resizeHandler = null;

        onMounted(async () => {
            await this.renderCharts(this.props);
        });

        onWillUpdateProps(async (nextProps) => {
            await this.renderCharts(nextProps);
        });

        onWillUnmount(() => {
            this.barChart?.dispose();
            this.pieChart?.dispose();
            if (this._resizeHandler) {
                window.removeEventListener("resize", this._resizeHandler);
            }
        });
    }

    // ================= MAIN =================
    async renderCharts(props) {
        const barEl = this.barRef.el;
        const pieEl = this.pieRef.el;
        if (!barEl || !pieEl) return;

        if (!this.barChart) this.barChart = echarts.init(barEl);
        if (!this.pieChart) this.pieChart = echarts.init(pieEl);

        const yardIds = Array.from(props?.selected_yards || []);

        const data = await this.orm.call(
            "stock.lot",
            "default_stock_lot",
            [],
            { selectedYards: yardIds }
        );

        this.barChart.setOption(this.buildBarOption(data), true);
        this.pieChart.setOption(this.buildPieOption(data), true);

        // Build table + total
        this.state.tableRows = this.buildTableData(data);

        if (!this._resizeHandler) {
            this._resizeHandler = () => {
                this.barChart.resize();
                this.pieChart.resize();
            };
            window.addEventListener("resize", this._resizeHandler);
        }
    }

    // ================= BAR CHART =================
    buildBarOption(data) {
        const yards = [...new Set(data.map(d => d.yard || "No Yard"))];
        const products = [...new Set(data.map(d => d.product_name))];

        const series = products.map(product => ({
            name: product,
            type: "bar",
            stack: "total",
            emphasis: { focus: "series" },
            data: yards.map(yard => {
                const row = data.find(
                    d => d.yard === yard && d.product_name === product
                );
                return row ? row.total_units : 0;
            }),
        }));

        return {
            title: {
                text: "Product Mix by Yard",
                left: "center",
            },
            tooltip: {
                trigger: "axis",
                axisPointer: { type: "shadow" },
            },
            legend: {
                type: "scroll",
                top: 35,
                title: { text: "Item Code" },
            },
            grid: {
                left: 60,
                right: 30,
                top: 90,
                bottom: 140,
            },
            xAxis: {
                type: "category",
                data: yards,
                axisLabel: {
                    interval: 0,
                    rotate: 30,
                    width: 140,
                    overflow: "break",
                },
            },
            yAxis: {
                type: "value",
                name: "Total Units",
            },
            series,
        };
    }

    // ================= PIE CHART =================
    buildPieOption(data) {
        const totals = {};
        data.forEach(d => {
            totals[d.product_name] =
                (totals[d.product_name] || 0) + d.total_units;
        });

        return {
            title: {
                text: "Overall Product Mix",
                left: "center",
                top: 10,
            },
            tooltip: {
                trigger: "item",
                formatter: "{b}: {c} ({d}%)",
            },
            legend: {
                orient: "vertical",
                right: 10,
                top: 90,
            },
            graphic: [
                {
                    type: "text",
                    right: 10,
                    top: 60,
                    style: {
                        text: "Item Code",
                        fontSize: 13,
                        fontWeight: "bold",
                        fill: "#333",
                    },
                },
            ],
            series: [
                {
                    name: "Products",
                    type: "pie",
                    radius: "55%",
                    center: ["40%", "55%"],
                    data: Object.entries(totals).map(([name, value]) => ({
                        name,
                        value,
                    })),
                },
            ],
        };
    }

    // ================= TABLE =================
    buildTableData(data) {
        const map = {};
        let grandTotal = 0;

        data.forEach(d => {
            const key = `${d.yard}__${d.product_name}`;

            if (!map[key]) {
                map[key] = {
                    yard: d.yard || "No Yard",
                    product: d.product_name,
                    total_units: 0,
                };
            }

            map[key].total_units += d.total_units;
            grandTotal += d.total_units;
        });

        this.state.totalUnits = grandTotal;

        return Object.values(map);
    }
}

ProductAvailability.template ="sitebox_storage_reporting.productAvailability";
