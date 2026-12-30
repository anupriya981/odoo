# -*- coding: utf-8 -*-
###############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2026-TODAY Cybrosys Technologies(<https://www.cybrosys.com>).
#    Author: Cybrosys Techno Solutions(<https://www.cybrosys.com>)
#
#    This program is under the terms of the Odoo Proprietary License v1.0 (OPL-1)
#    It is forbidden to publish, distribute, sublicense, or sell copies of the
#    Software or modified copies of the Software.
#
#    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
#    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
#    FITNESS FOR A PARTICULAR PURPOSE AND NON INFRINGEMENT. IN NO EVENT SHALL
#    THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,DAMAGES OR OTHER
#    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,ARISING
#    FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
#    DEALINGS IN THE SOFTWARE.
#
###############################################################################
"""
LMS Course models (S7-T01)
===========================
edu.lms.course.category  — simple category tag
education.lms.course     — course with lessons, quizzes and enrollments
"""
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class EduLmsCourseCategory(models.Model):
    """Course category — flat taxonomy for grouping courses."""

    _name = "edu.lms.course.category"
    _description = "LMS Course Category"
    _order = "name"

    name = fields.Char(string="Category Name", required=True)

    course_ids = fields.One2many(
        "education.lms.course",
        "category_id",
        string="Courses",
    )
    course_count = fields.Integer(
        string="Courses",
        compute="_compute_course_count",
    )

    @api.depends("course_ids")
    def _compute_course_count(self):
        for rec in self:
            rec.course_count = len(rec.course_ids)


class EducationLmsCourse(models.Model):
    """LMS Course — top-level container for lessons, quizzes and enrollments."""

    _name = "education.lms.course"
    _description = "LMS Course"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "title"
    _rec_name = "title"

    # ── Core fields ──────────────────────────────────────────────────────
    title = fields.Char(
        string="Course Title",
        required=True,
        tracking=True,
    )
    description = fields.Html(string="Description")
    thumbnail = fields.Binary(string="Thumbnail", attachment=True)
    category_id = fields.Many2one(
        "edu.lms.course.category",
        string="Category",
        ondelete="set null",
    )
    teacher_ids = fields.Many2many(
        "hr.employee",
        "education_lms_course_teacher_rel",
        "course_id",
        "employee_id",
        string="Teachers / Faculty",
        domain="[('is_faculty', '=', True)]",
    )

    # ── State / mode ─────────────────────────────────────────────────────
    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("published", "Published"),
            ("archived", "Archived"),
        ],
        string="Status",
        default="draft",
        required=True,
        tracking=True,
    )
    enrollment_mode = fields.Selection(
        selection=[
            ("open", "Open"),
            ("invite", "Invite Only"),
        ],
        string="Enrollment Mode",
        default="open",
        required=True,
    )
    active = fields.Boolean(string="Active", default=True)

    # ── Relational ───────────────────────────────────────────────────────
    lesson_ids = fields.One2many(
        "education.lms.lesson",
        "course_id",
        string="Lessons",
    )
    lesson_count = fields.Integer(
        string="Lessons",
        compute="_compute_lesson_count",
        store=True,
    )
    quiz_ids = fields.One2many(
        "edu.lms.quiz",
        "course_id",
        string="Quizzes",
    )
    program_id = fields.Many2one(
        'education.program',
        string='Program',
        help="If set, only students enrolled in this program can access the "
             "course. Leave empty to allow all students.",
    )

    # ── Smart-button computed fields ─────────────────────────────────────
    student_count = fields.Integer(
        string="Students",
        compute="_compute_student_count",
        help="Number of students who can access this course "
             "(based on program or all active students).",
    )
    quiz_attempt_count = fields.Integer(
        string="Quiz Attempts",
        compute="_compute_quiz_attempt_count",
        help="Total quiz attempts made on this course's quizzes.",
    )

    # ── Computed ─────────────────────────────────────────────────────────
    @api.depends("lesson_ids")
    def _compute_lesson_count(self):
        for rec in self:
            rec.lesson_count = len(rec.lesson_ids)

    @api.depends("program_id")
    def _compute_student_count(self):
        """Count students who can access each course based on program."""
        Enrollment = self.env["education.enrollment"].sudo()
        for rec in self:
            if rec.program_id:
                rec.student_count = Enrollment.search_count([
                    ("program_id", "=", rec.program_id.id),
                    ("state", "=", "active"),
                ])
            else:
                rec.student_count = Enrollment.search_count([
                    ("state", "=", "active"),
                ])

    @api.depends("quiz_ids")
    def _compute_quiz_attempt_count(self):
        """Count total quiz attempts across all quizzes in this course."""
        Attempt = self.env["edu.lms.quiz.attempt"].sudo()
        for rec in self:
            if rec.quiz_ids:
                rec.quiz_attempt_count = Attempt.search_count([
                    ("quiz_id", "in", rec.quiz_ids.ids),
                ])
            else:
                rec.quiz_attempt_count = 0

    # ── Actions ──────────────────────────────────────────────────────────
    def action_publish(self):
        for rec in self:
            rec.state = "published"

    def action_archive_course(self):
        for rec in self:
            rec.state = "archived"

    def action_reset_draft(self):
        for rec in self:
            rec.state = "draft"

    def action_view_students(self):
        """Smart button: open students who can access this course."""
        self.ensure_one()
        domain = [("state", "=", "active")]
        if self.program_id:
            domain.append(("program_id", "=", self.program_id.id))
        return {
            "type": "ir.actions.act_window",
            "name": _("Students — %s", self.title),
            "res_model": "education.enrollment",
            "view_mode": "list,form",
            "domain": domain,
            "context": {"create": False},
        }

    def action_view_quiz_attempts(self):
        """Smart button: open all quiz attempts for this course."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Quiz Attempts — %s", self.title),
            "res_model": "edu.lms.quiz.attempt",
            "view_mode": "list,form",
            "domain": [("quiz_id", "in", self.quiz_ids.ids)],
            "context": {"create": False},
        }
