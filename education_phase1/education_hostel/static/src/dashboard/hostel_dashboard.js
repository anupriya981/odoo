/** @odoo-module **/

import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { AnimatedValue } from "@education_hostel/dashboard/animated_value";
import { standardActionServiceProps } from "@web/webclient/actions/action_service";

const STATE_META = [
    { key: "available", label: "Empty", cls: "success" },
    { key: "partially_occupied", label: "Partly filled", cls: "info" },
    { key: "occupied", label: "Full", cls: "warning" },
    { key: "maintenance", label: "Maintenance", cls: "danger" },
];

export class HostelDashboard extends Component {
    static template = "education_hostel.Dashboard";
    static components = { AnimatedValue };
    static props = { ...standardActionServiceProps };

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = useState({ loading: true, propertyId: false, data: null });
        onWillStart(() => this.load());
    }

    async load() {
        this.state.loading = true;
        this.state.data = await this.orm.call(
            "education.hostel.dashboard",
            "get_dashboard_data",
            [],
            { property_id: this.state.propertyId || false }
        );
        this.state.loading = false;
    }

    async onPropertyChange(ev) {
        this.state.propertyId = parseInt(ev.target.value) || false;
        await this.load();
    }

    // ── Formatting ───────────────────────────────────────────────────────
    money(value) {
        const cur = this.state.data.currency;
        const num = new Intl.NumberFormat(undefined, {
            minimumFractionDigits: cur.decimals,
            maximumFractionDigits: cur.decimals,
        }).format(value || 0);
        return cur.position === "before" ? `${cur.symbol} ${num}` : `${num} ${cur.symbol}`;
    }

    stateLabel(state) {
        return { draft: "Draft", confirmed: "Confirmed", vacated: "Vacated" }[state] || state;
    }

    stateBadge(state) {
        return { draft: "text-bg-info", confirmed: "text-bg-success", vacated: "text-bg-secondary" }[state];
    }

    occupancyClass(pct) {
        if (pct >= 90) {
            return "bg-danger";
        }
        if (pct >= 70) {
            return "bg-warning";
        }
        return "bg-success";
    }

    // ── Chart data ───────────────────────────────────────────────────────
    get roomStates() {
        const rooms = this.state.data.rooms;
        return STATE_META.map((meta) => ({
            ...meta,
            count: rooms.state_count[meta.key],
        }));
    }

    get donutSegments() {
        const total = this.state.data.rooms.total_rooms;
        let offset = 25; // start at 12 o'clock
        return this.roomStates
            .filter((s) => s.count)
            .map((s) => {
                const pct = (s.count * 100) / total;
                const seg = { cls: s.cls, dash: `${pct} ${100 - pct}`, offset };
                offset -= pct;
                return seg;
            });
    }

    get attention() {
        const d = this.state.data;
        const items = [];
        if (d.fees.overdue_count) {
            items.push({ cls: "danger", icon: "fa-exclamation-triangle", text: `${d.fees.overdue_count} overdue fee invoice(s) · ${this.money(d.fees.overdue_amount)}`, click: () => this.openInvoices("overdue") });
        }
        if (d.allocations.draft) {
            items.push({ cls: "warning", icon: "fa-hourglass-half", text: `${d.allocations.draft} allocation(s) waiting for confirmation`, click: () => this.openAllocations("draft", "Pending Allocations") });
        }
        if (d.allocations.ending_soon_count) {
            items.push({ cls: "info", icon: "fa-calendar", text: `${d.allocations.ending_soon_count} stay(s) ending within 30 days`, click: () => this.openAllocations("confirmed", "Ending Soon") });
        }
        if (d.rooms.state_count.maintenance) {
            items.push({ cls: "secondary", icon: "fa-wrench", text: `${d.rooms.state_count.maintenance} room(s) under maintenance`, click: () => this.openRooms("maintenance") });
        }
        return items;
    }

    beds(tile) {
        return Array.from({ length: tile.capacity }, (_, i) => i < tile.occupied);
    }

    tileClass(state) {
        return STATE_META.find((s) => s.key === state).cls;
    }

    tileTitle(tile) {
        return `Room ${tile.room_no} · ${tile.type} · ${tile.occupied}/${tile.capacity} beds`;
    }

    compact(value) {
        if (!value) {
            return "";
        }
        const abs = Math.abs(value);
        if (abs >= 1e6) {
            return (value / 1e6).toFixed(1).replace(/\.0$/, "") + "M";
        }
        if (abs >= 1e3) {
            return (value / 1e3).toFixed(1).replace(/\.0$/, "") + "K";
        }
        return String(Math.round(value));
    }

    openRoom(id) {
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "education.hostel.room",
            res_id: id,
            views: [[false, "form"]],
        });
    }

    get trendMax() {
        return Math.max(1, ...this.state.data.fees.trend.map((t) => t.billed));
    }

    barHeight(value) {
        return Math.round((value * 100) / this.trendMax);
    }

    // ── Navigation ───────────────────────────────────────────────────────
    get propertyDomain() {
        return this.state.propertyId ? [["property_id", "=", this.state.propertyId]] : [];
    }

    openRooms(state) {
        const domain = [...this.propertyDomain];
        if (state) {
            domain.push(["state", "=", state]);
        }
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Hostel Rooms",
            res_model: "education.hostel.room",
            views: [[false, "list"], [false, "form"]],
            domain,
        });
    }

    openAllocations(state, name) {
        const domain = [...this.propertyDomain];
        if (state) {
            domain.push(["state", "=", state]);
        }
        if (name === "Ending Soon") {
            const today = new Date();
            const limit = new Date(today.getTime() + 30 * 86400000);
            const fmt = (d) => d.toISOString().slice(0, 10);
            domain.push(["date_to", ">=", fmt(today)], ["date_to", "<=", fmt(limit)]);
        }
        this.action.doAction({
            type: "ir.actions.act_window",
            name: name || "Hostel Allocations",
            res_model: "education.hostel.allocation",
            views: [[false, "list"], [false, "form"]],
            domain,
        });
    }

    openAllocation(id) {
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "education.hostel.allocation",
            res_id: id,
            views: [[false, "form"]],
        });
    }

    openInvoice(id) {
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "account.move",
            res_id: id,
            views: [[false, "form"]],
        });
    }

    openInvoices(kind) {
        const domain = [
            ["invoice_type", "=", "hostel_fee"],
            ["move_type", "=", "out_invoice"],
            ["state", "=", "posted"],
        ];
        if (this.state.propertyId) {
            domain.push(["room_id.property_id", "=", this.state.propertyId]);
        }
        if (kind === "unpaid" || kind === "overdue") {
            domain.push(["payment_state", "in", ["not_paid", "partial"]]);
        }
        if (kind === "overdue") {
            const today = new Date().toISOString().slice(0, 10);
            domain.push(["invoice_date_due", "<", today]);
        }
        this.action.doAction({
            type: "ir.actions.act_window",
            name: kind === "overdue" ? "Overdue Hostel Fees" : "Hostel Fees",
            res_model: "account.move",
            views: [[this.state.data.list_view_id, "list"], [false, "form"]],
            domain,
            context: { default_invoice_type: "hostel_fee", default_move_type: "out_invoice" },
        });
    }

    openProperty(id) {
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "education.hostel.property",
            res_id: id,
            views: [[false, "form"]],
        });
    }

    newAllocation() {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "New Allocation",
            res_model: "education.hostel.allocation",
            views: [[false, "form"]],
            target: "current",
        });
    }
}

registry.category("actions").add("education_hostel.dashboard", HostelDashboard);
