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
"""Examination Grading System & Grade Levels.

Configurable grading systems for schools and colleges (e.g. 10-Point CGPA,
Letter Grade, GPA scales) and individual percentage bracket evaluation.
"""
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class EducationExamGradeSystem(models.Model):
    """Configurable grading system for schools/colleges (e.g. 10-Point CGPA,
    Letter Grade, GPA)."""

    _name = "education.exam.grade.system"
    _description = "Examination Grading System"
    _order = "is_default desc, name"

    # ── 1. Basic Fields ──────────────────────────────────────────────────
    name = fields.Char(
        string="Grading System Name",
        required=True,
        help="e.g. Standard 10-Point Scale, US 4.0 GPA Scale, CBSE 9-Point "
             "Scale",
    )
    code = fields.Char(
        string="Code",
        help="Short code or identifier",
    )
    is_default = fields.Boolean(
        string="Default System",
        default=False,
        help="If checked, this grading system is used automatically when "
             "none is specified on an exam.",
    )
    description = fields.Text(
        string="Description / Policy",
        help="Institutional rules, passing criteria, or remarks for this "
             "grading scale.",
    )

    # ── 2. Relational Fields ─────────────────────────────────────────────
    line_ids = fields.One2many(
        comodel_name="education.exam.grade.line",
        inverse_name="grade_system_id",
        string="Grade Levels",
        copy=True,
        help="Grade levels of this scale: each has a percentage range, a "
             "grade, a grade point and a pass or fail status.",
    )

    # ── 3. Company & System Fields ───────────────────────────────────────
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institute",
        default=lambda self: self.env.company,
        help="Company/Campus this grading system belongs to. Leave empty for "
             "all companies.",
    )
    active = fields.Boolean(
        string="Active",
        default=True,
        help="Untick to archive this grading system without deleting it.",
    )

    # ── 4. Public Business Methods ───────────────────────────────────────
    def get_grade_info(self, percentage):
        """Evaluate a score percentage and return matching grade details."""
        self.ensure_one()
        for line in self.line_ids.sorted(
                key=lambda l: (l.sequence, -l.min_percentage)):
            if line.min_percentage <= percentage <= line.max_percentage:
                return {
                    "grade": line.name,
                    "grade_point": line.grade_point,
                    "pass_fail": line.pass_fail,
                    "description": line.description or "",
                }
        # Fallback if no specific bracket matches
        return {
            "grade": "F" if percentage < 50 else "P",
            "grade_point": 0.0,
            "pass_fail": "fail" if percentage < 50 else "pass",
            "description": "Unclassified",
        }

    @api.model
    def get_default_grade_system(self):
        """Id of the default grading system, or False when there is none."""
        grade_system = self.env["education.exam.grade.system"].search(
            [('is_default', '=', True)], limit=1)
        return grade_system.id if grade_system else False

    # ── 5. Constrains Methods ───────────────────────────────────────────
    @api.constrains("is_default", "company_id")
    def _check_default_grade_system(self):
        """Only one grading system can be the default for a company."""
        for rec in self:
            if rec.is_default:
                domain = [
                    ("is_default", "=", True),
                    ("id", "!=", rec.id),
                ]
                if rec.company_id:
                    domain.extend([
                        "|",
                        ("company_id", "=", False),
                        ("company_id", "=", rec.company_id.id),
                    ])
                if self.sudo().search_count(domain):
                    raise ValidationError(
                        _("There can only be one default grading system."))


class EducationExamGradeLine(models.Model):
    """Individual grade level within a grading scale."""

    _name = "education.exam.grade.line"
    _description = "Grading Scale Level"
    _order = "sequence, min_percentage desc"

    # ── 1. Basic Fields ──────────────────────────────────────────────────
    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Order in which the grade levels are listed.",
    )
    name = fields.Char(
        string="Grade",
        required=True,
        help="e.g. A+, A, Distinction, O, 10",
    )
    min_percentage = fields.Float(
        string="Min %",
        required=True,
        digits=(5, 2),
        help="Minimum percentage score to achieve this grade (inclusive)",
    )
    max_percentage = fields.Float(
        string="Max %",
        required=True,
        digits=(5, 2),
        help="Maximum percentage score for this grade (inclusive)",
    )
    grade_point = fields.Float(
        string="Grade Point",
        default=0.0,
        digits=(4, 2),
        help="Numeric weight or GPA value (e.g. 4.0, 10.0)",
    )
    pass_fail = fields.Selection(
        selection=[
            ("pass", "Pass"),
            ("fail", "Fail"),
        ],
        string="Result Status",
        default="pass",
        required=True,
        help="Whether a student scoring in this percentage range passes or "
             "fails the paper.",
    )
    description = fields.Char(
        string="Remarks",
        help="e.g. Outstanding, Excellent, Very Good, Average, Fail",
    )

    # ── 2. Relational Fields ─────────────────────────────────────────────
    grade_system_id = fields.Many2one(
        comodel_name="education.exam.grade.system",
        string="Grading System",
        required=True,
        ondelete="cascade",
        index=True,
        help="Grading system this grade level belongs to.",
    )

    # ── 3. Constrains Methods ───────────────────────────────────────────
    @api.constrains("min_percentage", "max_percentage")
    def _check_percentages(self):
        """Percentage limits must be within 0 and 100, minimum not above
        maximum.
        """
        for rec in self:
            if rec.min_percentage < 0.0 or rec.max_percentage > 100.0:
                raise ValidationError(
                    _("Percentage limits must be between 0.0% and 100.0%."))
            if rec.min_percentage > rec.max_percentage:
                raise ValidationError(
                    _(
                        "Min percentage (%.2f%%) cannot exceed Max "
                        "percentage (%.2f%%) for grade '%s'.",
                        rec.min_percentage,
                        rec.max_percentage,
                        rec.name,
                    )
                )
