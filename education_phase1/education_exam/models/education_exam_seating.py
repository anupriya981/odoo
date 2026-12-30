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
"""Exam Seating Plan & Invigilator Assignment (S4-T02, S4-T03).

education.exam.seating: One seating record per student per exam hall.
education.exam.invigilator: One invigilator record per faculty per hall per
date.
"""
from typing import Self

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from odoo.orm.types import ValuesType


class EducationExamSeating(models.Model):
    """Seating assignment — student -> exam hall + seat number."""

    _name = "education.exam.seating"
    _description = "Exam Seating Assignment"
    _order = "classroom_id, seat_no, id"

    # ── 1. Basic Fields ───────────────────────────────────────────────────
    seat_no = fields.Integer(
        string="Seat No.",
        default=0,
        help="Physical seat number in the exam hall. Must be unique per hall "
             "per exam.",
    )

    # ── 2. Relational Fields ──────────────────────────────────────────────
    exam_id = fields.Many2one(
        comodel_name="education.exam",
        string="Exam",
        required=True,
        ondelete="cascade",
        index=True,
        help="Examination this seat is assigned for.",
    )
    enrollment_id = fields.Many2one(
        comodel_name="education.enrollment",
        string="Student",
        required=True,
        domain="[('class_id', 'in',class_ids)]",
        ondelete="restrict",
        index=True,
        help="Student seated. The student must belong to one of the exam's "
             "classes and gets one seat per exam.",
    )
    classroom_id = fields.Many2one(
        comodel_name="education.classroom",
        string="Exam Hall",
        help="Exam hall the student is seated in.",
    )

    # ── 3. Related Fields ─────────────────────────────────────────────────
    student_name = fields.Char(
        string="Student Name",
        related="enrollment_id.student_name",
        store=True,
        readonly=True,
        help="Name of the student, taken from the enrollment.",
    )
    class_id = fields.Many2one(
        comodel_name="education.class",
        string="Class",
        related="enrollment_id.class_id",
        store=True,
        readonly=True,
        help="Class of the student, taken from the enrollment.",
    )
    class_ids = fields.Many2many(
        comodel_name="education.class",
        related="exam_id.class_ids",
        string="Classes",
        readonly=True,
        help="Classes sitting the exam, used to filter the students you can "
             "seat.",
    )

    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="enrollment_id.company_id",
        help="Institution of the student, taken from the enrollment.",
    )

    # ── 4. SQL Constraints ────────────────────────────────────────────────
    _exam_enrollment_uniq = models.Constraint(
        "UNIQUE(exam_id, enrollment_id)",
        "This student already has a seating assignment for this exam.",
    )
    _exam_seat_uniq = models.Constraint(
        "UNIQUE(exam_id, classroom_id, seat_no)",
        "This seat number is already taken in this exam hall.",
    )


class EducationExamInvigilator(models.Model):
    """Invigilator assignment — faculty supervises a hall on an exam date."""

    _name = "education.exam.invigilator"
    _description = "Exam Invigilator"
    _order = "date, classroom_id, id"

    # ── 1. Basic Fields ───────────────────────────────────────────────────
    date = fields.Date(
        string="Date",
        required=True,
        help="Day of the duty. It must fall within the exam period.",
    )
    subject = fields.Char(
        string="Subject / Session",
        help="Which paper / session this invigilator is assigned to.",
    )
    notes = fields.Char(
        string="Notes",
        help="Any remark about this duty.",
    )

    # ── 2. Relational Fields ──────────────────────────────────────────────
    exam_id = fields.Many2one(
        comodel_name="education.exam",
        string="Exam",
        required=True,
        ondelete="cascade",
        index=True,
        help="Examination being supervised.",
    )
    faculty_id = fields.Many2one(
        comodel_name="hr.employee",
        string="Faculty",
        required=True,
        help="Faculty member supervising the hall.",
    )
    classroom_id = fields.Many2one(
        comodel_name="education.classroom",
        string="Exam Hall",
        required=True,
        help="Exam hall to supervise.",
    )

    # ── 3. Related Fields ─────────────────────────────────────────────────
    faculty_name = fields.Char(
        string="Faculty Name",
        related="faculty_id.name",
        store=True,
        readonly=True,
        help="Name of the faculty member.",
    )

    # ── 4. Constrains Methods ─────────────────────────────────────────────
    @api.constrains("date", "exam_id")
    def _check_date_in_range(self):
        """The duty date must fall within the exam period."""
        for rec in self:
            exam = rec.exam_id
            if exam.date_from and exam.date_to:
                if not (exam.date_from <= rec.date <= exam.date_to):
                    raise ValidationError(
                        _(
                            "Invigilator date %s is outside exam period %s –"
                            " %s.",
                            rec.date,
                            exam.date_from,
                            exam.date_to,
                        )
                    )
