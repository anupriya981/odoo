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
from odoo import fields, models


class EducationSchoolRule(models.Model):
    """School rule definitions for academic and conduct guidelines."""

    _name = "education.school.rule"
    _description = "School Rule"
    _order = "name"

    # --- 1. Basic Fields ---
    name = fields.Char(string="Rule Title", required=True)
    active = fields.Boolean(default=True)
    description = fields.Text(string="Description", required=True)

    # --- 2. Selection Fields ---
    category = fields.Selection(
        [
            ("general", "General"),
            ("academic", "Academic"),
            ("uniform", "Uniform"),
            ("conduct", "Conduct"),
            ("other", "Other"),
        ],
        string="Category",
        default="general",
        required=True,
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        default=lambda self: self.env.company,
    )
