/** @odoo-module **/

import { Component, useState, onWillStart, onMounted, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

const flatpickr = window.flatpickr;

export class VendorBypassUsageReport extends Component {
    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");

        // OWL refs
        this.dateFromRef = useRef("dateFrom");
        this.dateToRef = useRef("dateTo");

        this.state = useState({
            data: [],
            summaryByReason: [],
            filters: {
                date_from: this.getDefaultDateFrom(),
                date_to: this.getDefaultDateTo(),
                user_name: 'all',
                bypassing_reason: 'all'
            },
            filterOptions: {
                users: [],
                reasons: []
            },
            loading: false,
            summary: {
                total_count: 0,
                total_amount: "0.00"
            }
        });

        onWillStart(async () => {
            await this.loadFilterOptions();
            await this.loadData();
        });

        onMounted(() => {
            this.initDatePickers();
        });
    }

    // =========================
    // DATE PICKER INIT
    // =========================
    initDatePickers() {
        if (!this.dateFromRef.el || !this.dateToRef.el) return;

        flatpickr(this.dateFromRef.el, {
            dateFormat: "m/d/Y",
            defaultDate: new Date(this.state.filters.date_from),
            onChange: (selectedDates, dateStr) => {
                this.state.filters.date_from = this.convertToBackendFormat(dateStr);
            }
        });

        flatpickr(this.dateToRef.el, {
            dateFormat: "m/d/Y",
            defaultDate: new Date(this.state.filters.date_to),
            onChange: (selectedDates, dateStr) => {
                this.state.filters.date_to = this.convertToBackendFormat(dateStr);
            }
        });
    }

    // =========================
    // DEFAULT DATES (FIXED)
    // =========================
    getDefaultDateFrom() {
        const d = new Date();
        return new Date(d.getFullYear(), d.getMonth(), 1)
            .toISOString()
            .split('T')[0];
    }

    getDefaultDateTo() {
        return new Date().toISOString().split('T')[0];
    }

    // =========================
    // FORMAT HELPERS
    // =========================
    convertToBackendFormat(dateStr) {
        if (!dateStr) return "";
        const [month, day, year] = dateStr.split("/");
        return `${year}-${month.padStart(2, "0")}-${day.padStart(2, "0")}`;
    }

    formatDate(dateStr) {
        if (!dateStr) return "";
        const [year, month, day] = dateStr.split("-");
        return `${month}/${day}/${year}`;
    }

    // =========================
    // DATA LOAD
    // =========================
    async loadFilterOptions() {
        const res = await this.orm.call("account.move", "get_vendor_bypass_report_filters", []);
        this.state.filterOptions = res;
    }

    async loadData() {
        this.state.loading = true;
        try {
            const [data, summary] = await Promise.all([
                this.orm.call("account.move", "get_vendor_bypass_report_data", [], this.state.filters),
                this.orm.call("account.move", "get_vendor_bypass_summary_by_reason", [], this.state.filters)
            ]);

            this.state.data = data;
            this.state.summaryByReason = summary;

            let total = 0;
            data.forEach(r => total += r.total || 0);

            this.state.summary.total_count = data.length;
            this.state.summary.total_amount = total.toLocaleString(undefined, {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            });

        } catch (e) {
            this.notification.add("Error loading report", { type: "danger" });
        } finally {
            this.state.loading = false;
        }
    }

    applyFilters() {
        this.loadData();
    }

    resetFilters() {
        Object.assign(this.state.filters, {
            date_from: this.getDefaultDateFrom(),
            date_to: this.getDefaultDateTo(),
            user_name: 'all',
            bypassing_reason: 'all'
        });

        this.initDatePickers();
        this.loadData();
    }
}

VendorBypassUsageReport.template = "by_pass_usage_report.vendor_bypass_usage";
registry.category("actions").add("vendor_bypass_usage_report", VendorBypassUsageReport);