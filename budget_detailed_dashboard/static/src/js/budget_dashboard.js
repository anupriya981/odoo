/** @odoo-module **/
/**
 * Odoo 18 – Budget Dashboard OWL Component
 *
 * Key Odoo-18 changes vs 17:
 *  - Import paths: `@odoo/owl` for Component, useState, onWillStart
 *  - `useService` still from `@web/core/utils/hooks`
 *  - `registry` from `@web/core/registry`
 *  - No `willStart()` lifecycle; use `onWillStart()` hook inside setup()
 *  - ORM service call syntax unchanged
 */

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class BudgetDashboard extends Component {
    static template = "budget_detailed_dashboard.BudgetDashboard";
    static props = {};  // Odoo 18: declare props explicitly (empty = no props)

    setup() {
        this.orm = useService("orm");

        this.state = useState({
            rows: [],
            loading: true,
            error: null,
            searchText: "",
            sortCol: "budget_name",
            sortAsc: true,
        });

        // Odoo 18 lifecycle: use onWillStart hook inside setup()
        onWillStart(async () => {
            await this._loadData();
        });
    }

    // ─── Data fetching ────────────────────────────────────────────────────────

    async _loadData() {
        this.state.loading = true;
        this.state.error = null;
        try {
            // ORM call: model → method → args → kwargs
            const result = await this.orm.call(
                "budget.dashboard",
                "get_budget_dashboard_data",
                [],
                {}
            );
            console.log("result amruthaaaaaa", result)
            this.state.rows = result || [];
        } catch (err) {
            this.state.error =
                (err.data && err.data.message) ||
                err.message ||
                "Failed to load budget data.";
        } finally {
            this.state.loading = false;
        }
    }

    // ─── Computed helpers ─────────────────────────────────────────────────────

    get filteredRows() {
        const q = (this.state.searchText || "").toLowerCase().trim();
        let rows = this.state.rows;

        if (q) {
            rows = rows.filter((r) =>
                Object.values(r).some((v) =>
                    String(v || "").toLowerCase().includes(q)
                )
            );
        }

        const col = this.state.sortCol;
        const dir = this.state.sortAsc ? 1 : -1;
        return [...rows].sort((a, b) => {
            const va = String(a[col] || "").toLowerCase();
            const vb = String(b[col] || "").toLowerCase();
            return va < vb ? -dir : va > vb ? dir : 0;
        });
    }

    _parseAmount(str) {
        if (!str) return 0;
        return parseFloat(str.replace(/[^0-9.-]/g, "")) || 0;
    }

    _fmt(n) {
        return (
            "$ " +
            n.toLocaleString("en-US", {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2,
            })
        );
    }

    get totalBudget() {
        return this._fmt(
            this.state.rows.reduce((s, r) => s + this._parseAmount(r.budget), 0)
        );
    }

    get totalAchieved() {
        return this._fmt(
            this.state.rows.reduce(
                (s, r) => s + this._parseAmount(r.achieved_amount),
                0
            )
        );
    }

    get totalCommitted() {
        return this._fmt(
            this.state.rows.reduce(
                (s, r) => s + this._parseAmount(r.committed_amount),
                0
            )
        );
    }

    get recordCount() {
        return this.state.rows.length;
    }

    sortIcon(col) {
        if (this.state.sortCol !== col) return "oi-arrows-v";     // Odoo 18 uses oi-* icons
        return this.state.sortAsc ? "oi-arrow-up" : "oi-arrow-down";
    }

    // ─── Event handlers ───────────────────────────────────────────────────────

    onSearch(ev) {
        this.state.searchText = ev.target.value;
    }

    sortBy(col) {
        if (this.state.sortCol === col) {
            this.state.sortAsc = !this.state.sortAsc;
        } else {
            this.state.sortCol = col;
            this.state.sortAsc = true;
        }
    }

    async onRefresh() {
        await this._loadData();
    }
}

// Register as a client action
registry.category("actions").add("budget_dashboard_action", BudgetDashboard);
