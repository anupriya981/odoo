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
"""Data provider for the printable Student Fee Statement."""

from odoo import api, fields, models

PAYMENT_LABELS = {
    "paid": "Paid",
    "in_payment": "In payment",
    "not_paid": "Not paid",
    "partial": "Partially paid",
    "reversed": "Reversed",
}
INSTALMENT_LABELS = {
    "draft": "Pending",
    "invoiced": "Invoiced",
    "partial": "Partially paid",
    "paid": "Paid",
    "overdue": "Overdue",
}


class ReportFeeStatement(models.AbstractModel):
    """Builds the figures shown on the Student Fee Statement PDF."""

    _name = "report.education_financial_management.fee_statement"
    _description = "Student Fee Statement"

    @api.model
    def _get_report_values(self, docids, data=None):
        """Collect the statement of each enrollment being printed."""
        enrollments = self.env["education.enrollment"].browse(docids)
        return {
            "doc_ids": docids,
            "doc_model": "education.enrollment",
            "docs": enrollments,
            "statement": {e.id: self._statement(e) for e in enrollments},
            "today": fields.Date.context_today(self),
        }

    @api.model
    def _statement(self, enrollment):
        """Invoices, instalments and balances of one student's fee statement.
        """
        today = fields.Date.context_today(self)
        invoices = enrollment.invoice_ids.filtered(
            lambda m: m.state == "posted").sorted(
            lambda m: (m.invoice_date or today, m.id))
        rows = []
        for inv in invoices:
            overdue = bool(
                inv.amount_residual > 0 and inv.invoice_date_due
                and inv.invoice_date_due < today)
            rows.append({
                "number": inv.name,
                "date": inv.invoice_date,
                "due": inv.invoice_date_due,
                "label": inv.invoice_line_labels or "",
                "total": inv.amount_total,
                "paid": inv.amount_total - inv.amount_residual,
                "balance": inv.amount_residual,
                "status": "Overdue" if overdue else PAYMENT_LABELS.get(
                    inv.payment_state, inv.payment_state or ""),
                "overdue": overdue,
            })
        instalments = [{
            "name": inst.name,
            "due": inst.due_date,
            "percentage": inst.percentage,
            "amount": inst.amount,
            "status": INSTALMENT_LABELS.get(inst.fee_state, inst.fee_state),
            "invoice": inst.invoice_id.name if inst.invoice_id
            and inst.invoice_id.state != "cancel" else "",
        } for inst in enrollment.installment_ids.sorted(
            lambda i: (i.sequence, i.due_date or today, i.id))]
        total = sum(r["total"] for r in rows)
        paid = sum(r["paid"] for r in rows)
        return {
            "invoices": rows,
            "instalments": instalments,
            "total": total,
            "paid": paid,
            "balance": total - paid,
            "overdue_amount": sum(r["balance"] for r in rows if r["overdue"]),
            "currency": enrollment.fee_plan_id.currency_id
            or self.env.company.currency_id,
        }
