/** @odoo-module **/

import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { AnimatedValue } from "@education_transport/dashboard/animated_value";
import { standardActionServiceProps } from "@web/webclient/actions/action_service";

const PLAN_LABELS = {
    month: "Monthly",
    quarter: "Quarterly",
    semester: "Semester",
    annual: "Annual",
};

const CONDITIONS = [
    { key: "good", label: "Good", cls: "success" },
    { key: "fair", label: "Fair", cls: "warning" },
    { key: "poor", label: "Poor", cls: "danger" },
];

export class TransportDashboard extends Component {
    static template = "education_transport.Dashboard";
    static components = { AnimatedValue };
    static props = { ...standardActionServiceProps };

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = useState({ loading: true, routeId: false, data: null });
        onWillStart(() => this.load());
    }

    async load() {
        this.state.loading = true;
        this.state.data = await this.orm.call(
            "education.transport.dashboard",
            "get_dashboard_data",
            [],
            { route_id: this.state.routeId || false }
        );
        this.state.loading = false;
    }

    async onRouteChange(ev) {
        this.state.routeId = parseInt(ev.target.value) || false;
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

    planLabel(plan) {
        return PLAN_LABELS[plan] || plan || "";
    }

    conditionClass(condition) {
        return CONDITIONS.find((c) => c.key === condition)?.cls || "secondary";
    }

    conditionLabel(condition) {
        return CONDITIONS.find((c) => c.key === condition)?.label || condition;
    }

    utilisationClass(pct) {
        if (pct > 100) {
            return "bg-danger";
        }
        if (pct >= 85) {
            return "bg-warning";
        }
        return "bg-success";
    }

    capPct(pct) {
        return Math.min(pct, 100);
    }

    serviceText(veh) {
        if (veh.days_since_service === null) {
            return "Never serviced";
        }
        return `${veh.last_service} · ${veh.days_since_service}d ago`;
    }

    // ── Chart data ───────────────────────────────────────────────────────
    get seatSummary() {
        const students = this.state.data.students.active;
        const seats = this.state.data.routes.rows.reduce((t, r) => t + r.seats, 0);
        const overflow = this.state.data.routes.rows.reduce(
            (t, r) => t + Math.max(r.students - r.seats, 0), 0
        );
        const used = students - overflow;
        return {
            seats,
            students,
            used: Math.max(used, 0),
            free: Math.max(seats - Math.max(used, 0), 0),
            over: overflow,
            pct: seats ? Math.round((Math.max(used, 0) * 1000) / seats) / 10 : 0,
        };
    }

    get seatLegend() {
        const s = this.seatSummary;
        return [
            { key: "used", label: "Seats filled", cls: "success", count: s.used },
            { key: "free", label: "Seats free", cls: "info", count: s.free },
            { key: "over", label: "Over capacity", cls: "danger", count: s.over },
        ];
    }

    get donutSegments() {
        const legend = this.seatLegend;
        const total = legend.reduce((t, s) => t + s.count, 0);
        let offset = 25;
        return legend
            .filter((s) => s.count && total)
            .map((s) => {
                const pct = (s.count * 100) / total;
                const seg = { cls: s.cls, dash: `${pct} ${100 - pct}`, offset };
                offset -= pct;
                return seg;
            });
    }

    get conditionStats() {
        const cond = this.state.data.vehicles.condition;
        return CONDITIONS.map((c) => ({ ...c, count: cond[c.key] }));
    }

    get trendMax() {
        return Math.max(1, ...this.state.data.fees.trend.map((t) => t.billed));
    }

    barHeight(value) {
        return Math.round((value * 100) / this.trendMax);
    }

    get attention() {
        const d = this.state.data;
        const items = [];
        if (d.fees.overdue_count) {
            items.push({
                cls: "danger",
                icon: "fa-exclamation-triangle",
                text: `${d.fees.overdue_count} overdue fee invoice(s) · ${this.money(d.fees.overdue_amount)}`,
                click: () => this.openInvoices("overdue"),
            });
        }
        if (d.routes.over_capacity_ids.length) {
            items.push({
                cls: "danger",
                icon: "fa-users",
                text: `${d.routes.over_capacity_ids.length} route(s) have more students than seats`,
                click: () => this.openRoutes("Routes Over Capacity", d.routes.over_capacity_ids),
            });
        }
        if (d.routes.no_vehicle_ids.length) {
            items.push({
                cls: "warning",
                icon: "fa-bus",
                text: `${d.routes.no_vehicle_ids.length} route(s) have no vehicle`,
                click: () => this.openRoutes("Routes Without Vehicle", d.routes.no_vehicle_ids),
            });
        }
        if (d.vehicles.condition.poor) {
            items.push({
                cls: "danger",
                icon: "fa-wrench",
                text: `${d.vehicles.condition.poor} vehicle(s) in poor condition`,
                click: () => this.openVehicles("Poor Condition", [["condition", "=", "poor"]]),
            });
        }
        if (d.vehicles.service_due) {
            items.push({
                cls: "warning",
                icon: "fa-calendar-check-o",
                text: `${d.vehicles.service_due} vehicle(s) not serviced in ${d.service_due_days}+ days`,
                click: () =>
                    this.openVehicles("Service Due", [
                        "|",
                        ["last_service_date", "=", false],
                        ["last_service_date", "<", d.service_cutoff],
                    ]),
            });
        }
        if (d.vehicles.no_driver) {
            items.push({
                cls: "info",
                icon: "fa-id-card-o",
                text: `${d.vehicles.no_driver} vehicle(s) without a driver`,
                click: () => this.openVehicles("No Driver", [["driver_id", "=", false]]),
            });
        }
        if (!this.state.routeId && d.vehicles.no_route) {
            items.push({
                cls: "secondary",
                icon: "fa-road",
                text: `${d.vehicles.no_route} vehicle(s) not on any route`,
                click: () => this.openVehicles("Not on a Route", [["route_id", "=", false]]),
            });
        }
        if (d.vehicles.contract_alerts) {
            items.push({
                cls: "warning",
                icon: "fa-file-text-o",
                text: `${d.vehicles.contract_alerts} vehicle contract(s) expiring or overdue`,
                click: () =>
                    this.openVehicles("Contracts Due", [
                        "|",
                        ["contract_renewal_overdue", "=", true],
                        ["contract_renewal_due_soon", "=", true],
                    ]),
            });
        }
        return items;
    }

    // ── Navigation ───────────────────────────────────────────────────────
    get routeDomain() {
        return this.state.routeId ? [["route_id", "=", this.state.routeId]] : [];
    }

    openVehicles(name, extra = []) {
        const listId = this.state.data.vehicle_list_view_id;
        this.action.doAction({
            type: "ir.actions.act_window",
            name: name || "School Vehicles",
            res_model: "fleet.vehicle",
            views: [[listId, "list"], [false, "form"]],
            domain: [["is_school_vehicle", "=", true], ...this.routeDomain, ...extra],
            context: { default_is_school_vehicle: true },
        });
    }

    openVehicle(id) {
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "fleet.vehicle",
            res_id: id,
            views: [[false, "form"]],
        });
    }

    openRoutes(name, ids) {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: name || "Routes",
            res_model: "education.transport.route",
            views: [[false, "list"], [false, "form"]],
            domain: ids ? [["id", "in", ids]] : [],
        });
    }

    openRoute(id) {
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "education.transport.route",
            res_id: id,
            views: [[false, "form"]],
        });
    }

    openAssignments(name, extra = []) {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: name || "Student Assignments",
            res_model: "education.transport.assignment",
            views: [[false, "list"], [false, "form"]],
            domain: [...this.routeDomain, ...extra],
        });
    }

    openAssignment(id) {
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "education.transport.assignment",
            res_id: id,
            views: [[false, "form"]],
        });
    }

    openStop(route, stop) {
        this.openAssignments(`Students — ${route.name} · ${stop.name}`, [
            ["route_id", "=", route.id],
            ["stop_id", "=", stop.id],
            ["state", "=", "active"],
        ]);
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
            ["invoice_type", "=", "transportation_fee"],
            ["move_type", "=", "out_invoice"],
            ["state", "=", "posted"],
        ];
        if (this.state.routeId) {
            domain.push(["assignment_id.route_id", "=", this.state.routeId]);
        }
        if (kind === "unpaid" || kind === "overdue") {
            domain.push(["payment_state", "in", ["not_paid", "partial"]]);
        }
        if (kind === "overdue") {
            domain.push(["invoice_date_due", "<", new Date().toISOString().slice(0, 10)]);
        }
        this.action.doAction({
            type: "ir.actions.act_window",
            name: kind === "overdue" ? "Overdue Transport Fees" : "Transportation Fees",
            res_model: "account.move",
            views: [[false, "list"], [false, "form"]],
            domain,
            context: { default_invoice_type: "transportation_fee", default_move_type: "out_invoice" },
        });
    }

    newAssignment() {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "New Assignment",
            res_model: "education.transport.assignment",
            views: [[false, "form"]],
            target: "current",
        });
    }
}

registry.category("actions").add("education_transport.dashboard", TransportDashboard);
