/** @odoo-module **/

import { Component, onMounted, useRef, useState, onWillStart } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { user } from "@web/core/user";
import { registry } from "@web/core/registry";

export class CapacityDashboard extends Component {
    static template = "capacity_and_demand_report.CapacityDashboardTemplate";

    setup() {
        this.orm = useService("orm");

        this.startDateRef = useRef("startDate");
        this.endDateRef = useRef("endDate");
        this.rangeMinRef = useRef("rangeMin");
        this.rangeMaxRef = useRef("rangeMax");

        this.state = useState({
            rows: [],
            totals: {
                total_demand: 0,
                new_demand: 0,
                on_floor: 0,
                on_hold: 0,
            },
            companies: [],
            selectedCompanies: [],
            facilities: [],
            cp_values: [],
            so_values: [],
            tile: {
                on_floor_demand: 0,
                on_hold_demand: 0,
                new_demand: 0,
                total_capacity: 0,
                excess_capacity: 0,
                excess_labor_cost: 0,
                working_days_left: 0,
                employee_count: 0,
            },
            selected_cp: "All",
            selected_so: "All",
        });
        onWillStart(async () => {
            const allowedCompanyIds = user.context.allowed_company_ids;

            this.state.companies = await this.orm.searchRead(
                "res.company",
                [["id", "in", allowedCompanyIds]],
                ["id", "name"]
            );

            this.state.selectedCompanies = [...allowedCompanyIds];

            this.state.cp_values = await this.orm.searchRead(
                "crm.lead",
                [
                    ["custom_project_no", "!=", false],
                    ["company_id", "in", allowedCompanyIds],
                ],
                ["custom_project_no"]
            );

            this.state.so_values = await this.orm.searchRead(
                "sale.order",
                [
                    ["company_id", "in", allowedCompanyIds],
                    ["opportunity_id.custom_project_no", "!=", false],
                ],
                ["id", "name"]
            );
        });

        this.chart = null;

        onMounted(() => {
            this.initChart();
            this.initDateRangeSlider();
        });
    }

    async loadDashboardData() {
        const startDate = this.startDateRef.el?.value;
        const endDate = this.endDateRef.el?.value;
        const result = await this.orm.call(
            "mrp.capacity.dashboard",
            "get_capacity_demand_data",
            [],
            {
                date_from: startDate,
                date_to: endDate,
                cp: this.state.selected_cp,
                so: this.state.selected_so,
                facility_ids: this.state.facilities,
            }
        );

        this.updateState(result);
        this.updateChart(result);
    }

    updateState(data) {
        let totalDemand = 0;
        let totalNew = 0;
        let totalFloor = 0;
        let totalHold = 0;

        data.forEach((row) => {
            totalDemand += row.total_demand_hours || 0;
            totalNew += row.new_demand_hours || 0;
            totalFloor += row.on_floor_demand_hours || 0;
            totalHold += row.on_hold_demand_hours || 0;
        });

        this.state.rows = data;
        this.state.totals = {
            total_demand: totalDemand,
            new_demand: totalNew,
            on_floor: totalFloor,
            on_hold: totalHold,
        };
    }


    async onCPchange(ev) {
        this.state.selected_cp = ev.target.value;
        this.state.selected_so = "All";

        let soDomain = [];

        if (this.state.selectedCompanies.length) {
            soDomain.push(["company_id", "in", this.state.selectedCompanies]);
        }

        if (this.state.selected_cp === "All") {

            soDomain.push(["opportunity_id", "!=", false]);

            this.state.so_values = await this.orm.searchRead(
                "sale.order",
                soDomain,
                ["id", "name", "opportunity_id"]
            );


        } else {

            let leadDomain = [
                ["custom_project_no", "=", this.state.selected_cp]
            ];

            const leads = await this.orm.searchRead(
                "crm.lead",
                leadDomain,
                ["id", "name"]
            );

            const leadIds = leads.map(l => l.id);

            if (leadIds.length) {

                soDomain.push(["opportunity_id", "in", leadIds]);

                this.state.so_values = await this.orm.searchRead(
                    "sale.order",
                    soDomain,
                    ["id", "name", "opportunity_id"]
                );

            } else {
                this.state.so_values = [];
            }
        }

        this.loadDashboardData();
        this.loadTileValues();
    }

    onSOChange(ev) {

        this.state.selected_so = ev.target.value;
        this.loadDashboardData();
        this.loadTileValues();
    }

    async onFacilityChange(ev) {
        const id = parseInt(ev.target.value);
        if (ev.target.checked) {
            if (!this.state.facilities.includes(id)) {
                this.state.facilities.push(id);
            }
        } else {
            this.state.facilities =
                this.state.facilities.filter(f => f !== id);
        }

        this.state.selected_cp = "All";
        this.state.selected_so = "All";

        let cpDomain = [["custom_project_no", "!=", false]];

        if (this.state.facilities.length) {
            cpDomain.push(["company_id", "in", this.state.facilities]);
        }
        this.state.cp_values = await this.orm.searchRead(
            "crm.lead",
            cpDomain,
            ["id", "custom_project_no"]
        );

        this.state.so_values = [];

        this.loadDashboardData();
        this.loadTileValues();
    }

    // ---------------- TILE VALUES ----------------
    async loadTileValues() {
        const startDate = this.startDateRef.el?.value;
        const endDate = this.endDateRef.el?.value;

        const tile_result = await this.orm.call(
            "mrp.capacity.dashboard",
            "get_tile_summary",
            [],
            {
                date_from: startDate,
                date_to: endDate,
                facility_ids: this.state.facilities,
            }
        );

        this.state.tile = tile_result;
    }

    // ---------------- CHART ----------------
    initChart() {
        const ctx = document.getElementById("demandCapacityChart");
        if (!ctx) return;

        this.chart = new Chart(ctx, {
            type: "line",
            data: {
                labels: [],
                datasets: [
                    { label: "New Demand", data: [], borderColor: "#8e44ad", borderWidth: 2 },
                    { label: "On Floor Demand", data: [], borderColor: "#28a745", borderWidth: 2 },
                    { label: "On Hold Demand", data: [], borderColor: "#dc3545", borderWidth: 2 },
                    { label: "Capacity", data: [], borderColor: "#f1c232", borderWidth: 3 },
                ],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        title: { display: true, text: "Hours" },
                    },
                },
            },
        });
    }

    updateChart(data) {
        if (!this.chart) return;

        const labels = [];
        const capacity = [];
        const newDemand = [];
        const onFloor = [];
        const onHold = [];

        data.forEach((row) => {
            labels.push(row.date_day);
            capacity.push(row.daily_workcenter_capacity || 0);
            newDemand.push(row.new_demand_hours || 0);
            onFloor.push(row.on_floor_demand_hours || 0);
            onHold.push(row.on_hold_demand_hours || 0);
        });

        this.chart.data.labels = labels;
        this.chart.data.datasets[0].data = newDemand;
        this.chart.data.datasets[1].data = onFloor;
        this.chart.data.datasets[2].data = onHold;
        this.chart.data.datasets[3].data = capacity;

        this.chart.update();
    }

    initDateRangeSlider() {
        const startInput = this.startDateRef.el;
        const endInput = this.endDateRef.el;
        const minSlider = this.rangeMinRef.el;
        const maxSlider = this.rangeMaxRef.el;

        if (!startInput || !endInput || !minSlider || !maxSlider) return;

        const baseDate = new Date(2026, 0, 1);
        const formatDate = (date) => date.toISOString().split("T")[0];

        const updateDates = () => {
            let minVal = parseInt(minSlider.value);
            let maxVal = parseInt(maxSlider.value);

            if (minVal > maxVal) {
                [minVal, maxVal] = [maxVal, minVal];
            }

            const start = new Date(baseDate);
            start.setDate(baseDate.getDate() + minVal);

            const end = new Date(baseDate);
            end.setDate(baseDate.getDate() + maxVal);

            startInput.value = formatDate(start);
            endInput.value = formatDate(end);

            this.loadDashboardData();
            this.loadTileValues();
        };

        minSlider.addEventListener("input", updateDates);
        maxSlider.addEventListener("input", updateDates);

        updateDates();
    }
}

registry.category("actions").add("capacity_demand_dashboard", CapacityDashboard);
