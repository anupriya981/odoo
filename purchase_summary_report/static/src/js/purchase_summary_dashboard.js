/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { registry } from "@web/core/registry";
import { parseDateTime, formatDate as formatDateOdoo } from "@web/core/l10n/dates";

export class PurchaseSummaryDashboard extends Component {
    static template = "purchase_summary_report.PurchaseSummaryDashboard";

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");

        // Define default date range (e.g. current year to date)
        const today = new Date();
        const firstDayOfYear = new Date(today.getFullYear(), 0, 1);

        this.state = useState({
            data: {},
            loading: true,
            date_from: firstDayOfYear.toISOString().split('T')[0],
            date_to: today.toISOString().split('T')[0],
        });

        onWillStart(async () => {
            await this.loadReportData();
        });
    }

    async loadReportData() {
        this.state.loading = true;

        let date_from_str = this.state.date_from ? this.state.date_from + " 00:00:00" : false;
        let date_to_str = this.state.date_to ? this.state.date_to + " 23:59:59" : false;

        const result = await this.orm.call(
            "purchase.summary.report",
            "get_report_data",
            [date_from_str, date_to_str],
            {}
        );
        this.state.data = result;
        this.state.loading = false;
    }

    applyFilters() {
        this.loadReportData();
    }

    formatCurrency(value) {
        if (!value && value !== 0) return "-";
        return new Number(value).toLocaleString("en-US", {
            style: "currency",
            currency: "USD",
        });
    }

    formatDate(dateStr) {
        if (!dateStr) return "-";
        try {
            // dateStr from backend is usually "YYYY-MM-DD HH:mm:ss" UTC
            const d = new Date(dateStr + "Z");
            return d.toLocaleDateString();
        } catch (e) {
            return dateStr;
        }
    }

    openOrder(resId) {
        // Open the specific purchase order form using its ID
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "purchase.order",
            res_id: resId,
            views: [[false, "form"]],
            target: "current",
        });
    }
}

registry.category("actions").add("purchase_summary_dashboard", PurchaseSummaryDashboard);
