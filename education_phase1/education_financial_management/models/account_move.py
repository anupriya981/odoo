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
###############################################################################
"""Account Move Extension for Education ERP.

Extends customer invoices with education enrollment links, fee installments,
fee component tracking, and aggregated line descriptions.
"""
from odoo import api, fields, models


class AccountMove(models.Model):
    """Extend account.move with student enrollment and fee tracking."""

    # Model Attributes
    _inherit = "account.move"

    # Relational Fields
    enrollment_id = fields.Many2one(
        "education.enrollment",
        string="Student Enrollment",
        index=True,
        ondelete="set null",
        help="Student enrollment record linked to this invoice.",
    )
    installment_id = fields.Many2one(
        "education.enrollment.installment",
        string="Fee Installment",
        index=True,
        ondelete="set null",
        help="Enrollment fee installment associated with this invoice.",
    )
    fee_component_ids = fields.Many2many(
        comodel_name="education.fee.component.type",
        string="Fee Components",
        help="Fee component types included in this invoice.",
    )

    # Related Fields
    student_name = fields.Char(
        string="Student",
        related="enrollment_id.student_name",
        store=True,
        readonly=True,
        help="Name of the student linked to this invoice.",
    )
    class_id = fields.Many2one(
        "education.class",
        string="Class",
        related="enrollment_id.class_id",
        store=True,
        readonly=True,
        help="Class or section of the enrolled student.",
    )
    academic_year_id = fields.Many2one(
        "education.academic.year",
        string="Academic Year",
        related="enrollment_id.academic_year_id",
        store=True,
        readonly=True,
        help="Academic year corresponding to the student enrollment.",
    )

    # Computed Fields
    invoice_line_labels = fields.Char(
        string="Invoice Line Labels",
        compute="_compute_invoice_line_labels",
        store=True,
        readonly=True,
        help="Unique labels/descriptions from all invoice lines, "
             "comma-separated.",
    )

    # Compute Methods
    @api.depends("invoice_line_ids.name", "invoice_line_ids.display_type")
    def _compute_invoice_line_labels(self):
        """Collect unique, non-empty invoice-line names (preserving
        first-seen order)."""
        for move in self:
            seen = []
            for line in move.invoice_line_ids:
                if line.display_type in ("line_section", "line_note"):
                    continue
                label = (line.name or "").strip()
                if label and label not in seen:
                    seen.append(label)
            move.invoice_line_labels = ", ".join(seen) if seen else False
