/** @odoo-module **/
/**
 * education_financial_management — Finance Dashboard (OWL client action)
 * Billing, collections, outstanding, ageing and fee status, with period,
 * academic year, class and fee-category filters. Self-contained: it has its
 * own base class, components and stylesheet and does not depend on
 * education_core.
 */
import { registry } from "@web/core/registry";
import { onWillStart } from "@odoo/owl";
import { FinanceDashboardBase } from "@education_financial_management/dashboard/finance_common";
import { BarList, DonutChart, KpiCard, TrendBars } from "@education_financial_management/dashboard/finance_components";

const CATEGORIES = [
    { key: "tuition", label: "Tuition & General" },
    { key: "hostel", label: "Hostel" },
    { key: "transport", label: "Transport" },
    { key: "exam", label: "Examination" },
];
const FEE_STATUS = [
    { key: "paid", label: "Fully paid", tone: "success" },
    { key: "partial", label: "Partially paid", tone: "info" },
    { key: "invoiced", label: "Invoiced", tone: "primary" },
    { key: "overdue", label: "Overdue", tone: "danger" },
    { key: "not_invoiced", label: "Not invoiced", tone: "secondary" },
];
const JOURNAL_TONES = ["primary", "success", "info", "warning", "danger", "secondary"];

export class EduFinanceDashboard extends FinanceDashboardBase {
    static template = "education_financial_management.Dashboard";
    static components = { KpiCard, DonutChart, TrendBars, BarList };
    defaultPeriod = "month";
    categories = CATEGORIES;

    setup() {
        super.setup();
        this.state.academic_year_id = "";
        this.state.category = "";
        onWillStart(() => this.load());
    }

    fetchData() {
        return this.orm.call("education.finance.dashboard", "get_dashboard_data", [], {
            filters: this.filterPayload,
        });
    }

    // ── Filters ──────────────────────────────────────────────────────
    get filterPayload() {
        const s = this.state;
        return {
            ...super.filterPayload,
            academic_year_id: s.academic_year_id ? parseInt(s.academic_year_id, 10) : false,
            category: s.category || false,
        };
    }

    get hasActiveFilters() {
        return super.hasActiveFilters || !!(this.state.academic_year_id || this.state.category);
    }

    resetFilters() {
        Object.assign(this.state, { academic_year_id: "", category: "" });
        super.resetFilters();
    }

    // ── Drill-down helpers ───────────────────────────────────────────
    get domains() {
        return this.state.data.domains;
    }

    addDays(isoDate, days) {
        const d = new Date(isoDate + "T00:00:00");
        d.setDate(d.getDate() + days);
        const pad = (n) => String(n).padStart(2, "0");
        return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
    }

    openInvoices(name, extra = []) {
        this.openList(name, "account.move", [...this.domains.invoices, ...extra], {
            default_move_type: "out_invoice",
        });
    }

    get unpaidTerm() {
        return [["payment_state", "in", ["not_paid", "partial"]]];
    }

    openUnpaid(name, extra = []) {
        this.openInvoices(name, [...this.unpaidTerm, ...extra]);
    }

    openEnrollments(name, extra = []) {
        this.openList(name, "education.enrollment", [...this.domains.enrollments, ...extra]);
    }

    openPayments(name, extra = []) {
        this.openList(name, "account.payment", [...this.domains.payments, ...extra]);
    }

    // ── KPI handlers ─────────────────────────────────────────────────
    onBilled() {
        this.openInvoices("Fees Billed", this.dateDomain("invoice_date"));
    }

    onCash() {
        this.openPayments("Payments Received", this.dateDomain("date"));
    }

    onCollectionRate() {
        this.action.doAction("education_financial_management.finance_report_invoice_action");
    }

    onOutstanding() {
        this.openUnpaid("Outstanding Fee Invoices");
    }

    onOverdue() {
        this.openUnpaid("Overdue Fee Invoices", [["invoice_date_due", "<", this.state.data.today]]);
    }

    onDueSoon() {
        const today = this.state.data.today;
        this.openUnpaid("Fees Due in the Next 30 Days", [
            ["invoice_date_due", ">=", today],
            ["invoice_date_due", "<=", this.addDays(today, 30)],
        ]);
    }

    onStudentsWithDues() {
        this.openEnrollments("Students with Fees Due", [["amount_due", ">", 0]]);
    }

    onToInvoice() {
        this.openList("Instalments to Invoice", "education.enrollment.installment", this.domains.instalments_to_invoice);
    }

    onDraftInvoices() {
        this.openList("Draft Fee Invoices", "account.move", this.domains.draft_invoices, {
            default_move_type: "out_invoice",
        });
    }

    onNoPlan() {
        this.openEnrollments("Students without a Fee Plan", [["fee_plan_id", "=", false]]);
    }

    // ── Chart data ───────────────────────────────────────────────────
    get trendRows() {
        return this.state.data.trend.map((t) => ({
            label: t.label,
            value: t.billed,
            value2: t.collected,
            tip: `Billed: ${this.money(t.billed)}`,
            tip2: `Collected: ${this.money(t.collected)}`,
        }));
    }

    get dailyRows() {
        return this.state.data.daily.map((d) => ({
            label: d.label,
            value: d.value,
            tip: `${d.date}: ${this.money(d.value)}`,
        }));
    }

    get ageingRows() {
        return this.state.data.ageing.map((b) => ({
            label: `${b.label} · ${b.count}`,
            value: b.amount,
            display: this.money(b.amount),
            onClick: () => {
                const extra = [];
                if (b.key === "current") {
                    extra.push("|", ["invoice_date_due", ">=", this.state.data.today], ["invoice_date_due", "=", false]);
                } else {
                    if (b.from) {
                        extra.push(["invoice_date_due", ">=", b.from]);
                    }
                    if (b.to) {
                        extra.push(["invoice_date_due", "<=", b.to]);
                    }
                }
                this.openUnpaid(`Unpaid — ${b.label}`, extra);
            },
        }));
    }

    get classRows() {
        return this.state.data.by_class.map((c) => ({
            label: c.label,
            value: c.value,
            display: this.money(c.value),
            onClick: () => this.openUnpaid(`Unpaid — ${c.label}`, [["class_id", "=", c.id || false]]),
        }));
    }

    get componentRows() {
        return this.state.data.by_component.map((c) => ({
            label: c.label,
            value: c.value,
            display: this.money(c.value),
            onClick: () =>
                this.openList(`Invoice lines — ${c.label}`, "account.move.line", [
                    ["product_id", "=", c.id],
                    ["move_id.move_type", "=", "out_invoice"],
                    ["move_id.state", "=", "posted"],
                    ...this.dateDomain("move_id.invoice_date"),
                ]),
        }));
    }

    get journalSegments() {
        return this.state.data.by_journal.map((j, i) => ({
            label: `${j.label} · ${j.count}`,
            value: j.value,
            display: this.money(j.value),
            tone: JOURNAL_TONES[i % JOURNAL_TONES.length],
            onClick: () => this.openPayments(`Payments — ${j.label}`, [
                ["journal_id", "=", j.id],
                ...this.dateDomain("date"),
            ]),
        }));
    }

    get statusSegments() {
        const counts = this.state.data.fee_status;
        return FEE_STATUS.map((s) => ({
            label: s.label,
            value: counts[s.key],
            tone: s.tone,
            onClick: () => this.openEnrollments(s.label, [["fee_state", "=", s.key]]),
        }));
    }

    get statusTotal() {
        return Object.values(this.state.data.fee_status).reduce((t, v) => t + v, 0);
    }

    get attention() {
        const d = this.state.data;
        const k = d.kpis;
        const items = [];
        if (k.overdue_count) {
            items.push({
                tone: "danger",
                icon: "fa-exclamation-triangle",
                text: `${k.overdue_count} overdue invoice(s) · ${this.money(k.overdue)}`,
                click: () => this.onOverdue(),
            });
        }
        if (k.to_invoice) {
            items.push({
                tone: "warning",
                icon: "fa-file-text-o",
                text: `${k.to_invoice} instalment(s) due but not invoiced`,
                click: () => this.onToInvoice(),
            });
        }
        if (k.draft_invoices) {
            items.push({
                tone: "info",
                icon: "fa-pencil",
                text: `${k.draft_invoices} draft fee invoice(s) to post`,
                click: () => this.onDraftInvoices(),
            });
        }
        if (k.no_fee_plan) {
            items.push({
                tone: "secondary",
                icon: "fa-list-alt",
                text: `${k.no_fee_plan} active student(s) without a fee plan`,
                click: () => this.onNoPlan(),
            });
        }
        if (k.due_soon_count) {
            items.push({
                tone: "info",
                icon: "fa-calendar",
                text: `${k.due_soon_count} invoice(s) fall due in the next 30 days · ${this.money(k.due_soon)}`,
                click: () => this.onDueSoon(),
            });
        }
        return items;
    }

    stateTone(state) {
        return { paid: "success", partial: "info", invoiced: "primary", overdue: "danger", not_invoiced: "secondary" }[state] || "secondary";
    }

    stateLabel(state) {
        return FEE_STATUS.find((s) => s.key === state)?.label || state;
    }
}

registry.category("actions").add("education_financial_management.dashboard", EduFinanceDashboard);
