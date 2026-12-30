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
"""education.subject — Subject / course model within an academic program."""
from odoo import api, fields, models


class EducationSubject(models.Model):
    """Subject / course within an academic program."""

    _name = "education.subject"
    _description = "Subject"
    _order = "program_id, sequence, name"
    _rec_name = "display_name"

    # ── Standard Fields
    name = fields.Char(
        string="Subject Name",
        required=True,
        translate=True,
        copy=False,
    )
    code = fields.Char(
        string="Code",
        size=20,
        copy=False,
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
    )
    active = fields.Boolean(
        string="Active",
        default=True,
    )

    # ── Relational Fields
    program_id = fields.Many2one(
        comodel_name="education.program",
        string="Program",
        required=True,
        ondelete="cascade",
        index=True,
    )
    department_id = fields.Many2one(
        comodel_name="education.department",
        string="Department",
        related="program_id.department_id",
    )
    class_ids = fields.One2many(
        comodel_name="education.class",
        related="program_id.class_ids",
        string="Classes",
        readonly=True,
    )

    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="program_id.company_id",
    )

    # ── Computed Fields
    display_name = fields.Char(
        string="Display Name",
        compute="_compute_display_name",
        store=True,
    )

    # ── SQL Constraints
    _program_code_uniq = models.Constraint(
        "UNIQUE(program_id, code)",
        "Subject code must be unique within a program.",
    )

    # ── Compute Methods
    @api.depends("code", "name")
    def _compute_display_name(self):
        for rec in self:
            rec.display_name = f"[{rec.code}] {rec.name}" if rec.code else (
                rec.name)
