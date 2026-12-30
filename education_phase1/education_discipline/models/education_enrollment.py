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

from odoo import api, fields, models, _


class EducationEnrollment(models.Model):
    """Extend enrollment with student discipline cases tracking and smart
    button."""

    _inherit = "education.enrollment"

    # --- 1. Base / Stored Fields ---
    discipline_case_ids = fields.One2many(
        "education.discipline.case",
        "enrollment_id",
        string="Discipline Cases",
        help="List of all discipline cases filed against this "
             "enrolled student.",
    )

    # --- 2. Computed Fields ---
    discipline_case_count = fields.Integer(
        string="Discipline Case Count",
        compute="_compute_discipline_case_count",
        help="Total number of discipline cases recorded for "
             "this student.",
    )

    # --- 3. Compute Methods ---
    @api.depends("discipline_case_ids")
    def _compute_discipline_case_count(self):
        """Count the discipline cases of each enrollment."""
        for record in self:
            record.discipline_case_count = len(record.discipline_case_ids)

    # --- 4. Action Methods ---
    def action_view_discipline_cases(self):
        """Open the discipline cases of this enrollment (smart button)."""
        self.ensure_one()
        return {
            "name": _("Discipline Cases"),
            "type": "ir.actions.act_window",
            "res_model": "education.discipline.case",
            "view_mode": "list,form",
            "domain": [("enrollment_id", "=", self.id)],
            "context": {"default_enrollment_id": self.id},
        }
