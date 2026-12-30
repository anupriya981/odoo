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
"""Bulk Mark Entry Wizard (S4-T09).

Select Exam + Class -> Enrolled active students x scheduled subjects load
automatically for teachers / administrators to enter and update marks in bulk.
"""
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class EducationExamMarkEntry(models.TransientModel):
    """Bulk mark entry wizard."""

    _name = "education.exam.mark.entry"
    _description = "Bulk Mark Entry Wizard"
    _rec_name = "exam_id"

    # ── 1. Relational Fields ──────────────────────────────────────────────
    exam_id = fields.Many2one(
        comodel_name="education.exam",
        string="Exam",
        required=True,
        readonly=True,
        help="Examination the marks are entered for.",
    )
    class_ids = fields.Many2many(
        comodel_name="education.class",
        relation="education_mark_entry",
        column1="mark_id",
        column2="class_id",
        string="Classes",
        help="Classes sitting the exam, to choose the class from.",
    )
    class_id = fields.Many2one(
        comodel_name="education.class",
        string="Class",
        required=True,
        domain="[('id','in',class_ids)]",
        help="Class whose students' marks you are entering.",
    )
    paper_id = fields.Many2one(
        comodel_name="education.exam.paper",
        string="Subject",
        domain="[('id','in',paper_ids)]",
        help="Subject (paper) to enter marks for.",
    )
    paper_ids = fields.Many2many(
        comodel_name="education.exam.paper",
        string="Subjects",
        compute="_compute_subject_ids",
        help="Papers of the exam available for the selected class.",
    )

    line_ids = fields.One2many(
        comodel_name="education.exam.mark.entry.line",
        inverse_name="wizard_id",
        string="Student Marks",
        help="One row per student: the marks scored, or tick Absent.",
    )

    # ── 2. Model / CRUD Overrides ─────────────────────────────────────────
    @api.model
    def default_get(self, fields_list):
        """Pre-fill the student lines when the exam and class are given."""
        res = super().default_get(fields_list)
        exam_id = res.get("exam_id") or self.env.context.get(
            "default_exam_id")
        class_id = res.get("class_id") or self.env.context.get(
            "default_class_id")
        if exam_id and class_id:
            exam = self.env["education.exam"].browse(exam_id)
            lines = self._get_exam_lines_data(exam, class_id)
            if lines:
                res["line_ids"] = lines
        return res

    # ── 3. Onchange Methods ───────────────────────────────────────────────
    @api.onchange("exam_id", "class_id", "paper_id")
    def _onchange_load(self):
        """Load all students x all exam subjects when both fields are set."""
        self.line_ids = [(5, 0, 0)]
        if not (self.exam_id and self.class_id and self.paper_id):
            return
        self.line_ids = self._get_exam_lines_data(self.exam_id,
                                                  self.class_id.id,
                                                  self.paper_id)

    @api.onchange("class_id")
    def _compute_subject_ids(self):
        """Offer the papers of the selected exam."""
        if not self.exam_id:
            self.paper_ids = []
        else:
            self.paper_ids = self.exam_id.subject_line_ids.ids

    # ── 4. Action Methods ─────────────────────────────────────────────────
    def action_save_marks(self):
        """Create or update education.exam.result for each line."""
        self.ensure_one()
        if not self.line_ids:
            raise UserError(_("No student lines to save."))

        result_model = self.env["education.exam.result"]
        saved = 0
        for line in self.line_ids:
            existing = result_model.search([
                ("exam_id", "=", self.exam_id.id),
                ("enrollment_id", "=", line.enrollment_id.id),
                ("subject_id", "=", line.subject_id.id),
            ], limit=1)

            vals = {
                "marks_obtained": line.marks_obtained,
                "absent": line.absent,
                "max_marks": line.max_marks,
                "pass_marks": line.pass_marks,
            }
            if self.exam_id.state in ("result_published", "closed"):
                vals["state"] = "published"

            if existing:
                existing.write(vals)
            else:
                result_model.create({
                    "exam_id": self.exam_id.id,
                    "enrollment_id": line.enrollment_id.id,
                    "subject_id": line.subject_id.id,
                    **vals,
                })
            saved += 1

        self.exam_id.sudo().message_post(
            body=_("Marks saved for %d entries — %s.", saved,
                   self.class_id.name),
            author_id=self.env.user.partner_id.id,
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Results — %s", self.class_id.name),
            "res_model": "education.exam.result",
            "view_mode": "list,form",
            "domain": [
                ("exam_id", "=", self.exam_id.id),
                ("class_id", "=", self.class_id.id),
            ],
        }

    # ── 5. Private Helpers ────────────────────────────────────────────────
    def _get_exam_lines_data(self, exam, class_id, paper_id):
        """Prepare command tuples for mark entry lines."""
        enrollments = self.env["education.enrollment"].search([
            ("class_id", "=", class_id),
            ("state", "=", "active"),
        ], order="student_name")

        if not enrollments or not paper_id:
            return []

        result_model = self.env["education.exam.result"]
        lines = []
        for enr in enrollments:
            existing = result_model.search([
                ("exam_id", "=", exam.id),
                ("enrollment_id", "=", enr.id),
                ("subject_id", "=", paper_id.subject_id.id),
            ], limit=1)
            lines.append((0, 0, {
                "enrollment_id": enr.id,
                "subject_id": paper_id.subject_id.id,
                "max_marks": paper_id.max_marks,
                "pass_marks": paper_id.pass_marks,
                "marks_obtained": (
                    existing.marks_obtained if existing else 0.0),
                "absent": existing.absent if existing else False,
            }))
        return lines


class EducationExamMarkEntryLine(models.TransientModel):
    """Mark entry line item for an individual student and subject."""

    _name = "education.exam.mark.entry.line"
    _description = "Mark Entry Line"
    _order = "student_name, subject_id, id"

    # ── 1. Basic Fields ───────────────────────────────────────────────────
    marks_obtained = fields.Float(
        string="Marks",
        default=0.0,
        help="Marks scored by the student. Ignored when the student is "
             "absent.",
    )
    absent = fields.Boolean(
        string="Absent",
        default=False,
        help="Tick if the student did not attend this paper.",
    )

    # ── 2. Relational Fields ──────────────────────────────────────────────
    wizard_id = fields.Many2one(
        comodel_name="education.exam.mark.entry",
        string="Wizard",
        ondelete="cascade",
        required=True,
        help="Mark entry wizard this line belongs to.",
    )
    enrollment_id = fields.Many2one(
        comodel_name="education.enrollment",
        string="Student",
        required=True,
        readonly=True,
        help="Student the marks are entered for.",
    )
    subject_id = fields.Many2one(
        comodel_name="education.subject",
        string="Subject",
        required=True,
        readonly=True,
        help="Subject the marks are entered for.",
    )

    # ── 3. Related Fields ─────────────────────────────────────────────────
    student_name = fields.Char(
        string="Student Name",
        related="enrollment_id.student_name",
        store=True,
        readonly=True,
        help="Name of the student.",
    )

    # ── 4. Computed Fields ────────────────────────────────────────────────
    max_marks = fields.Float(
        string="Max",
        compute="_compute_exam_marks",
        readonly=True,
        help="Maximum marks of the paper.",
    )
    pass_marks = fields.Float(
        string="Pass",
        compute="_compute_exam_marks",
        readonly=True,
        help="Minimum marks needed to pass the paper.",
    )

    # ── 5. Compute Methods ────────────────────────────────────────────────
    @api.depends("wizard_id.exam_id", "subject_id")
    def _compute_exam_marks(self):
        """Maximum and pass marks of the line's subject in the exam."""
        for line in self:
            exam = line.wizard_id.exam_id
            if exam and line.subject_id:
                exam_subj = exam.subject_line_ids.filtered(
                    lambda s: s.subject_id == line.subject_id
                )[:1]
                line.max_marks = exam_subj.max_marks if exam_subj else 0.0
                line.pass_marks = exam_subj.pass_marks if exam_subj else 0.0
            else:
                line.max_marks = 0.0
                line.pass_marks = 0.0

    # ── 6. Constrains Methods ─────────────────────────────────────────────
    @api.constrains("marks_obtained", "absent", "max_marks")
    def _check_marks_obtained(self):
        """Marks cannot be negative or higher than the maximum marks."""
        for line in self:
            if line.marks_obtained < 0:
                raise ValidationError(
                    _("Marks obtained cannot be less than 0.")
                )
            if line.marks_obtained > line.max_marks:
                raise ValidationError(
                    _(
                        "Marks obtained (%(marks)s) cannot be greater than "
                        "the maximum mark (%(max)s) for %(subject)s.",
                        marks=line.marks_obtained,
                        max=line.max_marks,
                        subject=line.subject_id.name,
                    )
                )
