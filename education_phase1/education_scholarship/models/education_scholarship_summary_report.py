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
"""Data provider for the printable Scholarship Summary report."""

from collections import Counter

from odoo import api, models

PAYMENT_LABELS = {
    "paid": "Paid",
    "not_paid": "Not paid",
    "partial": "Partially paid",
    "in_payment": "In payment",
    "reversed": "Reversed",
}


class EducationScholarshipSummary(models.AbstractModel):
    """Builds the figures shown on the Scholarship Summary PDF."""

    _name = "education.scholarship.summary"
    _description = "Scholarship Summary"

    @api.model
    def _get_report_values(self, docids, data=None):
        """Collect the summary figures of each scholarship being printed."""
        scholarships = self.env["education.scholarship"].browse(docids)
        return {
            "doc_ids": docids,
            "doc_model": "education.scholarship",
            "docs": scholarships,
            "summary": {rec.id: self._summarise(rec) for rec in scholarships},
        }

    @staticmethod
    def _bill_status(invoice):
        """Readable status of a scholarship bill (draft, cancelled, payment).
        """
        if not invoice:
            return "No bill"
        if invoice.state == "draft":
            return "Draft bill"
        if invoice.state == "cancel":
            return "Cancelled"
        return PAYMENT_LABELS.get(invoice.payment_state,
                                  invoice.payment_state or "")

    def _summarise(self, scholarship):
        """Application counts, utilisation, amounts and awardees of one
        scholarship.
        """
        applications = self.env["education.scholarship.application"].search(
            [("scholarship_id", "=", scholarship.id)])
        counts = Counter(applications.mapped("state"))
        approved = applications.filtered(lambda a: a.state == "approved")
        decided = counts.get("approved", 0) + counts.get("rejected", 0)
        seats = scholarship.available_scholarships
        incomes = [a.family_income for a in applications if a.family_income]

        rows = []
        for app in approved.sorted("application_date"):
            rows.append({
                "number": app.name,
                "student": app.student_id.student_name or "",
                "class": app.student_id.class_id.display_name or "",
                "date": app.application_date,
                "income": app.family_income,
                "amount": scholarship.amount,
                "bill": self._bill_status(app.invoice_id),
            })

        disbursed = sum(
            abs(a.invoice_id.amount_total_signed)
            - abs(a.invoice_id.amount_residual_signed)
            for a in approved
            if a.invoice_id and a.invoice_id.state == "posted")
        return {
            "total": len(applications),
            "draft": counts.get("draft", 0),
            "submitted": counts.get("submitted", 0),
            "review": counts.get("review", 0),
            "approved": counts.get("approved", 0),
            "rejected": counts.get("rejected", 0),
            "approval_rate": round(
                counts.get("approved", 0) * 100.0 / decided, 1
            ) if decided else 0.0,
            "seats": seats,
            "seats_left": max(seats - counts.get("approved", 0), 0)
            if seats else None,
            "utilisation": round(
                counts.get("approved", 0) * 100.0 / seats, 1
            ) if seats else None,
            "approved_amount": scholarship.amount * counts.get("approved", 0),
            "disbursed": disbursed,
            "avg_income": round(sum(incomes) / len(incomes), 2)
            if incomes else 0.0,
            "type": dict(scholarship._fields["scholarship_type"].selection
                         ).get(scholarship.scholarship_type, ""),
            "state": dict(scholarship._fields["state"].selection
                          ).get(scholarship.state, ""),
            "awardees": rows,
        }


class ReportScholarshipSummary(models.AbstractModel):
    """Report entry point.

    Odoo looks up a QWeb report's data provider under the name
    ``report.<report_name>``, so this thin model is required next to
    ``education.scholarship.summary``. Its name is kept short to stay within
    PostgreSQL's 63-character identifier limit.
    """

    _name = "report.education_scholarship.scholarship_summary"
    _inherit = "education.scholarship.summary"
    _description = "Scholarship Summary Report"
