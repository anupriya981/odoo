# -*- coding: utf-8 -*-
###############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2026-TODAY Cybrosys Technologies(
#    <https://www.cybrosys.com>).
#    Author: Cybrosys Techno Solutions(<https://www.cybrosys.com>)
#
#    This program is under the terms of the Odoo Proprietary License v1.0 (
#    OPL-1)
#    It is forbidden to publish, distribute, sublicense, or sell copies of the
#    Software or modified copies of the Software.
#
#    THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
#    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
#    FITNESS FOR A PARTICULAR PURPOSE AND NON INFRINGEMENT. IN NO EVENT SHALL
#    THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,DAMAGES OR OTHER
#    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,ARISING
#    FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
#    DEALINGS IN THE SOFTWARE.
#
"""Data provider for the Finance Dashboard (OWL client action).

Everything is read with the current user's rights (no sudo). "Fee invoices"
are posted customer invoices linked to an enrollment, plus hostel, transport
and exam fee invoices. Money is summed in company currency.
"""

from datetime import date

from dateutil.relativedelta import relativedelta

from odoo import api, fields, models

NON_TUITION_TYPES = ["hostel_fee", "transportation_fee", "exam_fee"]
CATEGORY_DOMAINS = {
    "tuition": [("invoice_type", "not in", NON_TUITION_TYPES)],
    "hostel": [("invoice_type", "=", "hostel_fee")],
    "transport": [("invoice_type", "=", "transportation_fee")],
    "exam": [("invoice_type", "=", "exam_fee")],
}
UNPAID_STATES = ("not_paid", "partial")
TREND_DAYS = 14


class EducationFinanceDashboard(models.AbstractModel):
    """Aggregates fee figures for the Finance Dashboard."""

    _name = "education.finance.dashboard"
    _description = "Finance Dashboard Data Provider"

    @api.model
    def get_dashboard_data(self, filters=None):
        """Return every figure shown on the dashboard.

        ``filters``: {"date_from", "date_to", "academic_year_id",
        "class_id", "category"}

        * period: billed / collected / trend end-point / payments
        * year, class: everything
        * category (tuition / hostel / transport / exam): invoices only
        Outstanding, overdue and ageing are always "as of today".
        """
        f = self._clean_filters(filters)
        today = fields.Date.context_today(self)
        Move = self.env["account.move"]
        Payment = self.env["account.payment"]
        Enrollment = self.env["education.enrollment"]

        inv_base = self._invoice_domain(f)
        pay_base = self._payment_domain(f)
        enr_domain = self._enrollment_domain(f)
        period_inv = inv_base + self._date_domain("invoice_date", f)
        period_pay = pay_base + self._date_domain("date", f)
        unpaid = inv_base + [("payment_state", "in", UNPAID_STATES)]

        # ── Period figures ───────────────────────────────────────────
        billed, billed_count = self._sum(
            Move, period_inv, "amount_total_signed")
        pending_of_billed, _n = self._sum(
            Move, period_inv, "amount_residual_signed")
        cash, cash_count = self._sum(Payment, period_pay, "amount")

        # ── Snapshot figures (as of today) ───────────────────────────
        outstanding, unpaid_count = self._sum(
            Move, unpaid, "amount_residual_signed")
        overdue_domain = unpaid + [("invoice_date_due", "<", today)]
        overdue, overdue_count = self._sum(
            Move, overdue_domain, "amount_residual_signed")
        soon_domain = unpaid + [
            ("invoice_date_due", ">=", today),
            ("invoice_date_due", "<=", today + relativedelta(days=30))]
        due_soon, due_soon_count = self._sum(
            Move, soon_domain, "amount_residual_signed")

        inst_domain = [
            ("invoice_id", "=", False),
            ("due_date", "<=", today),
            ("enrollment_id.state", "=", "active"),
        ] + self._in_enrollment(f)

        dues_domain = enr_domain + [("amount_due", ">", 0)]
        draft_domain = [("move_type", "=", "out_invoice"),
                        ("state", "=", "draft")] + self._scope_domain() \
            + self._filter_terms(f)
        no_plan_domain = enr_domain + [("fee_plan_id", "=", False)]

        return {
            "currency": self._currency(),
            "year_options": [
                {"id": y.id, "name": y.display_name}
                for y in self.env["education.academic.year"].search([])],
            "class_options": [
                {"id": c.id, "name": c.display_name}
                for c in self.env["education.class"].search([])],
            "domains": {
                name: self._jsonable(domain) for name, domain in (
                    ("invoices", inv_base),
                    ("payments", pay_base),
                    ("enrollments", enr_domain),
                    ("instalments_to_invoice", inst_domain),
                    ("draft_invoices", draft_domain),
                    ("no_plan", no_plan_domain),
                )
            },
            "today": fields.Date.to_string(today),
            "kpis": {
                "billed": billed,
                "billed_count": billed_count,
                "cash": cash,
                "cash_count": cash_count,
                "collection_rate": round(
                    (billed - pending_of_billed) * 100.0 / billed, 1
                ) if billed else 0.0,
                "outstanding": outstanding,
                "unpaid_count": unpaid_count,
                "overdue": overdue,
                "overdue_count": overdue_count,
                "due_soon": due_soon,
                "due_soon_count": due_soon_count,
                "students_with_dues": Enrollment.search_count(dues_domain),
                "to_invoice": self.env[
                    "education.enrollment.installment"].search_count(
                    inst_domain),
                "draft_invoices": Move.search_count(draft_domain),
                "no_fee_plan": Enrollment.search_count(no_plan_domain),
            },
            "ageing": self._ageing(unpaid, today),
            "trend": self._trend(inv_base, pay_base, today),
            "daily": self._daily_collections(pay_base, f, today),
            "by_class": self._outstanding_by_class(unpaid),
            "by_component": self._by_component(period_inv),
            "by_journal": self._by_journal(period_pay),
            "fee_status": self._fee_status(enr_domain),
            "defaulters": self._defaulters(dues_domain),
            "overdue_invoices": self._invoice_rows(
                overdue_domain, today, "invoice_date_due, id"),
            "upcoming": self._invoice_rows(
                unpaid + [("invoice_date_due", ">=", today),
                          ("invoice_date_due", "<=",
                           today + relativedelta(days=7))],
                today, "invoice_date_due, id"),
            "recent_payments": self._recent_payments(pay_base),
        }

    # ══════════════════════════════════════════════════════════════════
    # Domains
    # ══════════════════════════════════════════════════════════════════
    @api.model
    def _scope_domain(self):
        """Posted-or-draft customer invoices that count as fee invoices."""
        return ["|", ("enrollment_id", "!=", False),
                ("invoice_type", "in", NON_TUITION_TYPES)]

    @api.model
    def _filter_terms(self, f):
        """Domain terms for the year, class and fee category filters."""
        domain = []
        if f["academic_year_id"]:
            domain.append(("academic_year_id", "=", f["academic_year_id"]))
        if f["class_id"]:
            domain.append(("class_id", "=", f["class_id"]))
        if f["category"] in CATEGORY_DOMAINS:
            domain += CATEGORY_DOMAINS[f["category"]]
        return domain

    @api.model
    def _invoice_domain(self, f):
        """Posted fee invoices matching the filters."""
        return ([("move_type", "=", "out_invoice"),
                 ("state", "=", "posted")]
                + self._scope_domain() + self._filter_terms(f))

    @api.model
    def _payment_domain(self, f):
        """Inbound customer payments of students matching the filters."""
        domain = [
            ("payment_type", "=", "inbound"),
            ("partner_type", "=", "customer"),
            ("state", "not in", ["draft", "canceled", "rejected"]),
            ("partner_id.enrollment_ids", "!=", False),
        ]
        if f["academic_year_id"]:
            domain.append(("partner_id.enrollment_ids.academic_year_id", "=",
                           f["academic_year_id"]))
        if f["class_id"]:
            domain.append(("partner_id.enrollment_ids.class_id", "=",
                           f["class_id"]))
        return domain

    @api.model
    def _enrollment_domain(self, f):
        """Active enrollments matching the year and class filters."""
        domain = [("state", "=", "active")]
        if f["academic_year_id"]:
            domain.append(("academic_year_id", "=", f["academic_year_id"]))
        if f["class_id"]:
            domain.append(("class_id", "=", f["class_id"]))
        return domain

    @api.model
    def _in_enrollment(self, f):
        """Year and class filter terms applied through ``enrollment_id``."""
        domain = []
        if f["academic_year_id"]:
            domain.append(("enrollment_id.academic_year_id", "=",
                           f["academic_year_id"]))
        if f["class_id"]:
            domain.append(("enrollment_id.class_id", "=", f["class_id"]))
        return domain

    @staticmethod
    def _date_domain(field, f):
        """Domain terms limiting ``field`` to the filter's date range."""
        domain = []
        if f["date_from"]:
            domain.append((field, ">=", f["date_from"]))
        if f["date_to"]:
            domain.append((field, "<=", f["date_to"]))
        return domain

    @api.model
    def _clean_filters(self, filters):
        """Sanitise the filters sent by the client."""
        filters = filters or {}

        def _to_date(value):
            """Convert ``value`` to a date, ``False`` if invalid."""
            try:
                return fields.Date.to_date(value) if value else False
            except (ValueError, TypeError):
                return False

        def _to_int(value):
            """Convert ``value`` to an int, ``0`` if invalid."""
            try:
                return int(value or 0)
            except (TypeError, ValueError):
                return 0

        date_from = _to_date(filters.get("date_from"))
        date_to = _to_date(filters.get("date_to"))
        if date_from and date_to and date_from > date_to:
            date_from, date_to = date_to, date_from
        category = filters.get("category")
        return {
            "date_from": date_from,
            "date_to": date_to,
            "academic_year_id": _to_int(filters.get("academic_year_id")),
            "class_id": _to_int(filters.get("class_id")),
            "category": category if category in CATEGORY_DOMAINS else False,
        }

    @api.model
    def _currency(self):
        """Currency symbol, position and decimals of the company."""
        currency = self.env.company.currency_id
        return {"symbol": currency.symbol, "position": currency.position,
                "decimals": currency.decimal_places}

    @staticmethod
    def _jsonable(domain):
        """Domain safe to send to the client (dates become strings)."""
        return [term if isinstance(term, str) else tuple(
            fields.Date.to_string(x) if isinstance(x, date) else x
            for x in term) for term in domain]

    @staticmethod
    def _sum(model, domain, field):
        """Return ``(sum of field, record count)`` for ``domain``."""
        rows = model._read_group(domain, [], [f"{field}:sum", "__count"])
        return (rows[0][0] or 0.0, rows[0][1]) if rows else (0.0, 0)

    # ══════════════════════════════════════════════════════════════════
    # Blocks
    # ══════════════════════════════════════════════════════════════════
    @api.model
    def _ageing(self, unpaid, today):
        """Unpaid amounts and counts in five ageing buckets."""
        Move = self.env["account.move"]
        buckets = [
            ("current", "Not yet due", today, None),
            ("1_30", "1–30 days", today - relativedelta(days=30),
             today - relativedelta(days=1)),
            ("31_60", "31–60 days", today - relativedelta(days=60),
             today - relativedelta(days=31)),
            ("61_90", "61–90 days", today - relativedelta(days=90),
             today - relativedelta(days=61)),
            ("90_plus", "90+ days", None, today - relativedelta(days=91)),
        ]
        rows = []
        for key, label, start, end in buckets:
            if key == "current":
                domain = unpaid + ["|", ("invoice_date_due", ">=", today),
                                   ("invoice_date_due", "=", False)]
            else:
                domain = list(unpaid)
                if start:
                    domain.append(("invoice_date_due", ">=", start))
                if end:
                    domain.append(("invoice_date_due", "<=", end))
            amount, count = self._sum(Move, domain, "amount_residual_signed")
            rows.append({
                "key": key, "label": label, "amount": amount, "count": count,
                "from": fields.Date.to_string(start) if start else False,
                "to": fields.Date.to_string(end) if end else False,
            })
        return rows

    @api.model
    def _trend(self, inv_base, pay_base, today):
        """Billed vs cash collected for the last 6 months."""
        Move = self.env["account.move"]
        Payment = self.env["account.payment"]
        month_start = today.replace(day=1)
        rows = []
        for offset in range(5, -1, -1):
            start = month_start - relativedelta(months=offset)
            end = start + relativedelta(months=1)
            billed, _n = self._sum(Move, inv_base + [
                ("invoice_date", ">=", start), ("invoice_date", "<", end)],
                "amount_total_signed")
            cash, _n = self._sum(Payment, pay_base + [
                ("date", ">=", start), ("date", "<", end)], "amount")
            rows.append({"label": start.strftime("%b"), "billed": billed,
                         "collected": cash})
        return rows

    @api.model
    def _daily_collections(self, pay_base, f, today):
        """Payments received per day over the last days of the period."""
        end = min(f["date_to"], today) if f["date_to"] else today
        start = end - relativedelta(days=TREND_DAYS - 1)
        if f["date_from"] and f["date_from"] > start:
            start = f["date_from"]
        rows = self.env["account.payment"]._read_group(
            pay_base + [("date", ">=", start), ("date", "<=", end)],
            ["date:day"], ["amount:sum"])
        result = []
        for day, amount in sorted(rows, key=lambda r: r[0]):
            key = fields.Date.to_string(day)
            result.append({"label": key[8:10] + "/" + key[5:7],
                           "date": key, "value": amount or 0.0})
        return result

    @api.model
    def _outstanding_by_class(self, unpaid, limit=8):
        """Top classes (max. 8) by unpaid amount."""
        rows = self.env["account.move"]._read_group(
            unpaid, ["class_id"], ["amount_residual_signed:sum"])
        result = [{
            "id": klass.id,
            "label": klass.display_name if klass else "No class",
            "value": amount or 0.0,
        } for klass, amount in rows]
        result.sort(key=lambda r: r["value"], reverse=True)
        return result[:limit]

    @staticmethod
    def _prefix(domain, prefix):
        """Prefix field names of a domain (e.g. for move lines)."""
        return [term if isinstance(term, str)
                else (prefix + term[0], term[1], term[2]) for term in domain]

    @api.model
    def _by_component(self, period_inv, limit=8):
        """Top fee components (max. 8) by billed amount."""
        domain = self._prefix(period_inv, "move_id.") + [
            ("display_type", "=", "product"), ("product_id", "!=", False)]
        rows = self.env["account.move.line"]._read_group(
            domain, ["product_id"], ["price_subtotal:sum"])
        result = [{
            "id": product.id,
            "label": product.display_name,
            "value": amount or 0.0,
        } for product, amount in rows]
        result.sort(key=lambda r: r["value"], reverse=True)
        return result[:limit]

    @api.model
    def _by_journal(self, period_pay):
        """Payments received per journal."""
        rows = self.env["account.payment"]._read_group(
            period_pay, ["journal_id"], ["amount:sum", "__count"])
        return sorted([{
            "id": journal.id,
            "label": journal.display_name,
            "value": amount or 0.0,
            "count": count,
        } for journal, amount, count in rows],
            key=lambda r: r["value"], reverse=True)

    @api.model
    def _fee_status(self, enr_domain):
        """Number of active students per fee status."""
        counts = dict(self.env["education.enrollment"]._read_group(
            enr_domain, ["fee_state"], ["__count"]))
        return {key: counts.get(key, 0) for key in (
            "paid", "partial", "invoiced", "overdue", "not_invoiced")}

    @api.model
    def _defaulters(self, dues_domain, limit=8):
        """Students with the highest outstanding balance."""
        rows = self.env["education.enrollment"].search(
            dues_domain, order="amount_due desc, id", limit=limit)
        return [{
            "id": e.id,
            "student": e.student_name or "",
            "class": e.class_id.display_name or "",
            "due": e.amount_due,
            "paid": e.amount_paid,
            "state": e.fee_state,
        } for e in rows]

    @api.model
    def _invoice_rows(self, domain, today, order, limit=6):
        """Invoice rows for the overdue and upcoming lists."""
        rows = self.env["account.move"].search(domain, order=order,
                                               limit=limit)
        return [{
            "id": m.id,
            "student": m.student_name or m.partner_id.name or "",
            "class": m.class_id.display_name or "",
            "due_date": fields.Date.to_string(m.invoice_date_due) or "",
            "days": (today - m.invoice_date_due).days
            if m.invoice_date_due else 0,
            "amount": m.amount_residual_signed,
        } for m in rows]

    @api.model
    def _recent_payments(self, pay_base, limit=8):
        """Most recent payments received."""
        rows = self.env["account.payment"].search(
            pay_base, order="date desc, id desc", limit=limit)
        return [{
            "id": p.id,
            "name": p.name or "",
            "student": p.partner_id.name or "",
            "journal": p.journal_id.display_name or "",
            "date": fields.Date.to_string(p.date) or "",
            "amount": p.amount,
        } for p in rows]
