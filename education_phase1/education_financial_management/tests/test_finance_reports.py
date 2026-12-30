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
"""Tests — finance reporting, dashboard data and fee statement."""

import json

from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFinanceReporting(TransactionCase):
    """Tests of the finance SQL reports, dashboard data and fee statement."""

    def test_report_views_are_queryable(self):
        """Every SQL view builds and all its fields map to real columns."""
        for model in ("education.finance.report.invoice",
                      "education.finance.report.component",
                      "education.finance.report.payment",
                      "education.finance.report.instalment"):
            with self.subTest(model=model):
                Report = self.env[model]
                Report.search_read([], limit=1)  # selects every column
                self.assertGreaterEqual(Report.search_count([]), 0)

    def test_invoice_report_aggregates(self):
        """Pivot-style grouping works on the invoice analysis view."""
        Report = self.env["education.finance.report.invoice"]
        rows = Report._read_group(
            [], ["fee_category", "ageing"],
            ["amount_billed:sum", "amount_pending:sum", "__count"])
        for _category, _ageing, billed, pending, count in rows:
            self.assertGreaterEqual(count, 1)
            self.assertLessEqual(pending, billed + 0.01)

    def test_dashboard_data(self):
        """The dashboard payload is complete and JSON serialisable."""
        dash = self.env["education.finance.dashboard"]
        data = dash.get_dashboard_data()
        json.dumps(data)  # must be JSON serialisable for the client
        for key in ("kpis", "ageing", "trend", "daily", "by_class",
                    "by_component", "by_journal", "fee_status", "defaulters",
                    "overdue_invoices", "upcoming", "recent_payments",
                    "domains", "year_options", "class_options"):
            self.assertIn(key, data)
        self.assertEqual(len(data["trend"]), 6)
        self.assertEqual(len(data["ageing"]), 5)
        self.assertEqual(
            set(data["fee_status"]),
            {"paid", "partial", "invoiced", "overdue", "not_invoiced"})

    def test_dashboard_filters(self):
        """Each fee category and date range gives a valid payload."""
        dash = self.env["education.finance.dashboard"]
        for category in ("tuition", "hostel", "transport", "exam"):
            data = dash.get_dashboard_data({
                "category": category,
                "date_from": "2026-01-01", "date_to": "2026-12-31"})
            json.dumps(data)
            self.assertGreaterEqual(data["kpis"]["outstanding"], 0.0)
        cleaned = dash._clean_filters({
            "date_from": "2026-10-10", "date_to": "2026-10-01",
            "class_id": "x", "category": "bogus"})
        self.assertLessEqual(cleaned["date_from"], cleaned["date_to"])
        self.assertEqual(cleaned["class_id"], 0)
        self.assertFalse(cleaned["category"])

    def test_fee_statement(self):
        """The fee statement balances and its PDF renders."""
        enrollment = self.env["education.enrollment"].search([], limit=1)
        if not enrollment:
            self.skipTest("no enrollment available")
        values = self.env[
            "report.education_financial_management.fee_statement"
        ]._get_report_values(enrollment.ids)
        statement = values["statement"][enrollment.id]
        self.assertAlmostEqual(
            statement["balance"], statement["total"] - statement["paid"])
        html, _fmt = self.env["ir.actions.report"]._render_qweb_html(
            "education_financial_management.fee_statement", enrollment.ids)
        self.assertIn(b"Student Fee Statement", html)
