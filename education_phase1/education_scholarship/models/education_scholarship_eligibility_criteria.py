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
"""Scholarship Eligibility Criteria Rule Model."""

from odoo import api, fields, models


class EducationScholarshipEligibilityCriteria(models.Model):
    """Specific condition or rule linking a scholarship to a criteria with
    operators."""

    _name = "education.scholarship.eligibility.criteria"
    _description = "Scholarship Eligibility Criteria"

    # --- Basic Fields ---
    operator = fields.Selection(
        [
            ("=", "Equal to"),
            ("!=", "Not equal to"),
            (">", "Greater than"),
            (">=", "Greater than or equal to"),
            ("<", "Less than"),
            ("<=", "Less than or equal to"),
            ("ilike", "Contains"),
            ("is_set", "Is Set"),
            ("in", "In"),
            ("not in", "Not in"),
        ],
        string="Operator",
        default="=",
        required=True,
        help="Comparison operator applied to the criterion value.",
    )
    value = fields.Char(
        string="Value",
        help="Benchmark value or threshold for this eligibility rule.",
    )
    is_require_document = fields.Boolean(
        string="Need Document",
        default=False,
        help="Check if supporting document is mandatory for this criterion.",
    )

    # --- Relational Fields ---
    criteria_id = fields.Many2one(
        "education.scholarship.criteria",
        string="Criteria",
        required=True,
        ondelete="cascade",
        help="Master criteria definition referenced by this rule.",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="criteria_id.company_id",
        help="Educational institution or company owning this record.",
    )

    # --- Compute Methods ---
    @api.depends("criteria_id.name", "operator", "value")
    def _compute_display_name(self):
        """Display name: the criterion, its operator and its value."""
        for rec in self:
            parts = [rec.criteria_id.name or "", rec.operator or "",
                     rec.value or ""]
            rec.display_name = " ".join(
                p for p in parts if p).strip() or "Criteria"
