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
"""Scholarship Criteria Master Model."""

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class EducationScholarshipCriteria(models.Model):
    """Master criteria definitions for scholarship eligibility."""

    _name = "education.scholarship.criteria"
    _description = "Scholarship Criteria"
    _order = "name"

    # --- Basic Fields ---
    name = fields.Char(
        string="Criteria",
        required=True,
        help="Name or title of the scholarship eligibility criteria.",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        default=lambda self: self.env.company,
        help="Educational institution or company owning this criteria.",
    )

    # --- Constrains Methods ---
    @api.constrains("name")
    def _check_unique_name(self):
        """Criteria names must be unique, ignoring case."""
        for rec in self:
            if rec.name:
                domain = [
                    ("name", "=ilike", rec.name.strip()),
                    ("id", "!=", rec.id),
                ]
                if self.search_count(domain) > 0:
                    raise ValidationError(
                        _("A scholarship criteria with this name already "
                          "exists!")
                    )
