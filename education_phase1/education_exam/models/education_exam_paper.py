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
"""Exam Subject Schedule Line.

Represents an individual subject paper scheduled within an examination event:
date, start time, duration, maximum marks, passing score, and assigned
classroom/hall.
"""
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class EducationExamSubject(models.Model):
    """One subject (paper) within an exam — date, time, marks, room."""

    _name = "education.exam.paper"
    _description = "Exam Subject Schedule"
    _order = "exam_date, exam_time, id"
    _rec_name = "subject_id"

    # ── 1. Basic Fields ───────────────────────────────────────────────────
    exam_date = fields.Date(
        string="Date",
        required=True,
        help="Day on which this paper is held.",
    )
    exam_time = fields.Float(
        string="Start Time",
        required=True,
        default=9.0,
        help="24-hour format, e.g. 9.5 = 09:30",
    )
    duration_hours = fields.Float(
        string="Duration (hrs)",
        default=3.0,
        help="Length of the paper in hours, e.g. 2.5 for two and a half "
             "hours.",
    )
    max_marks = fields.Float(
        string="Max Marks",
        required=True,
        default=100.0,
        help="Maximum marks a student can score in this paper. Must be "
             "greater than zero.",
    )

    # ── 2. Relational Fields ──────────────────────────────────────────────
    exam_id = fields.Many2one(
        comodel_name="education.exam",
        string="Exam",
        required=True,
        ondelete="cascade",
        index=True,
        help="Examination this paper belongs to.",
    )
    subject_id = fields.Many2one(
        comodel_name="education.subject",
        string="Subject",
        domain="[('class_ids', 'in', class_ids)]",
        required=True,
        ondelete="restrict",
        index=True,
        help="Subject examined by this paper. Only subjects taught to the "
             "exam's classes can be chosen.",
    )

    classroom_id = fields.Many2one(
        comodel_name="education.classroom",
        string="Exam Hall",
        required=True,
        help="Exam hall where this paper is held.",
    )

    class_ids = fields.Many2many(
        comodel_name="education.class",
        related="exam_id.class_ids",
        string="Classes",
        readonly=True,
        help="Classes sitting this exam, taken from the exam.",
    )

    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="exam_id.company_id",
        help="Institution this paper belongs to, taken from the exam.",
    )
    # ── 3. Computed Fields ────────────────────────────────────────────────

    pass_marks = fields.Float(
        string="Pass Marks",
        compute="_compute_pass_marks",
        store=True,
        readonly=False,
        required=True,
        help="Minimum marks needed to pass this paper. Calculated from the "
             "lowest passing grade of the exam's grading system; you can "
             "overwrite it. It cannot exceed the maximum marks.",
    )

    # ── 4. Compute Methods ────────────────────────────────────────────────
    @api.depends(
        "max_marks",
        "exam_id.grade_system_id.line_ids.pass_fail",
        "exam_id.grade_system_id.line_ids.min_percentage",
    )
    def _compute_pass_marks(self):
        """Pass marks from the lowest passing grade of the grading system."""
        for rec in self:
            if rec.exam_id and rec.exam_id.grade_system_id:
                passing_lines = rec.exam_id.grade_system_id.line_ids.filtered(
                    lambda line: line.pass_fail != "fail"
                ).sorted("grade_point")
                if passing_lines:
                    rec.pass_marks = ((passing_lines[
                                          0].min_percentage * rec.max_marks)
                                      / 100.0)
                    continue
            rec.pass_marks = 0.0

    # ── 5. Constrains Methods ─────────────────────────────────────────────
    @api.constrains("pass_marks", "max_marks")
    def _check_marks(self):
        """Pass marks cannot exceed the maximum marks."""
        for rec in self:
            if rec.pass_marks > rec.max_marks:
                raise ValidationError(
                    _(
                        "Pass marks cannot exceed max marks for subject "
                        "'%s'.",
                        rec.subject_id.name,
                    )
                )
            if rec.max_marks <= 0:
                raise ValidationError(
                    _("Max marks must be greater than zero."))
