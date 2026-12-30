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
"""Dedicated Single-Result Revaluation Mark Update Wizard (S4-T06).

Opens directly from an individual exam result or approved revaluation request.
Displays the exact student, examination, class, and prominent subject context.
Enables the teacher/evaluator to input the revised score, change reason,
and save/publish.
"""
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class EducationExamResultRevaluate(models.TransientModel):
    """Wizard to input revised marks for an approved re-evaluation."""

    _name = "education.exam.result.revaluate"
    _description = "Revaluate Single Result Wizard"

    # ── 1. Basic Fields ───────────────────────────────────────────────────
    new_marks = fields.Float(
        string="Revised Marks",
        required=True,
        default=0.0,
        help="Marks after the re-evaluation. They replace the current marks.",
    )
    absent = fields.Boolean(
        string="Mark as Absent",
        default=False,
        help="Tick if the re-evaluation shows the student was absent.",
    )
    change_reason = fields.Text(
        string="Reason for Mark Revision",
        help="Why the marks are being revised. Saved in the result's change "
             "history.",
    )
    publish_result = fields.Boolean(
        string="Publish Result Now",
        default=True,
        help="If checked, marks are saved and result status is set to "
             "Published immediately.",
    )

    # ── 2. Relational Fields ──────────────────────────────────────────────
    result_id = fields.Many2one(
        comodel_name="education.exam.result",
        string="Exam Result",
        required=True,
        readonly=True,
        help="The result being revised.",
    )

    # ── 3. Related Fields ─────────────────────────────────────────────────
    exam_id = fields.Many2one(
        comodel_name="education.exam",
        string="Examination",
        related="result_id.exam_id",
        readonly=True,
        help="Examination of the result.",
    )
    student_name = fields.Char(
        string="Student Name",
        related="result_id.student_name",
        readonly=True,
        help="Name of the student.",
    )
    class_id = fields.Many2one(
        comodel_name="education.class",
        string="Class",
        related="result_id.class_id",
        readonly=True,
        help="Class of the student.",
    )
    subject_id = fields.Many2one(
        comodel_name="education.subject",
        string="Subject",
        related="result_id.subject_id",
        readonly=True,
        help="Subject of the result.",
    )
    current_marks = fields.Float(
        string="Original / Current Marks",
        related="result_id.marks_obtained",
        readonly=True,
        help="Marks currently recorded on the result.",
    )
    max_marks = fields.Float(
        string="Max Marks",
        related="result_id.max_marks",
        readonly=True,
        help="Maximum marks of the paper.",
    )
    pass_marks = fields.Float(
        string="Pass Marks",
        related="result_id.pass_marks",
        readonly=True,
        help="Minimum marks needed to pass the paper.",
    )
    current_grade = fields.Char(
        string="Current Grade",
        related="result_id.grade",
        readonly=True,
        help="Grade currently recorded on the result.",
    )

    # ── 4. Computed Fields ────────────────────────────────────────────────
    student_reason = fields.Text(
        string="Student Reason for Revaluation",
        compute="_compute_student_reason",
        readonly=True,
        help="Reason the student gave for asking for a re-evaluation.",
    )

    # ── 5. Compute Methods ────────────────────────────────────────────────
    @api.depends("result_id")
    def _compute_student_reason(self):
        """Reason given in the approved revaluation request of the result."""
        for rec in self:
            approved_req = rec.result_id.reevaluation_ids.filtered(
                lambda r: r.state == "approved"
            )[:1]
            if approved_req:
                rec.student_reason = approved_req.reason
            else:
                latest_req = rec.result_id.reevaluation_ids.sorted(
                    key=lambda r: r.id, reverse=True
                )[:1]
                rec.student_reason = (
                    latest_req.reason if latest_req else _(
                        "No student request text.")
                )

    # ── 6. Constrains Methods ─────────────────────────────────────────────
    @api.constrains("new_marks", "absent", "max_marks")
    def _check_new_marks(self):
        """New marks cannot be negative or higher than the maximum marks."""
        for rec in self:
            if not rec.absent:
                if rec.new_marks < 0:
                    raise ValidationError(
                        _("Marks obtained cannot be negative."))
                if rec.max_marks and rec.new_marks > rec.max_marks:
                    raise ValidationError(
                        _(
                            "Revised marks (%(marks).1f) cannot exceed "
                            "maximum marks (%(max).1f) for %(subject)s.",
                            marks=rec.new_marks,
                            max=rec.max_marks,
                            subject=rec.subject_id.name,
                        )
                    )

    # ── 7. Action Methods ─────────────────────────────────────────────────
    def action_confirm_revaluation(self):
        """Update result marks, log audit history, and optionally publish."""
        self.ensure_one()
        result = self.result_id
        reason_text = (self.change_reason or "").strip() or _(
            "Revaluation mark update.")
        is_admin = self.env.user.has_group(
            "education_core.group_education_admin")
        should_publish = bool(self.publish_result and is_admin)
        vals = {
            "marks_obtained": 0.0 if self.absent else self.new_marks,
            "absent": self.absent,
            "_change_reason": reason_text,
            "state": "published" if should_publish else "draft",
        }
        result.write(vals)

        # Mark approved revaluation requests as re-evaluated
        approved_requests = result.reevaluation_ids.filtered(
            lambda r: r.state == "approved"
        )
        if approved_requests:
            approved_requests.sudo().write({"state": "revaluated"})
            for req in approved_requests:
                req.sudo().message_post(
                    body=_(
                        "Revaluation completed by %(user)s. Revised Marks: "
                        "%(new).1f (Old: %(old).1f). Remarks: %(remarks)s",
                        user=self.env.user.name,
                        new=result.marks_obtained,
                        old=self.current_marks,
                        remarks=reason_text,
                    ),
                    author_id=self.env.user.partner_id.id,
                )

        # Post message to exam chatter
        if result.exam_id:
            result.exam_id.sudo().message_post(
                body=_(
                    "Revaluation applied by %(user)s for %(student)s (%("
                    "subject)s). New Marks: %(new).1f (Old: %(old).1f). "
                    "Remarks: %(remarks)s",
                    user=self.env.user.name,
                    student=self.student_name,
                    subject=self.subject_id.name,
                    new=result.marks_obtained,
                    old=self.current_marks,
                    remarks=(self.change_reason or "").strip() or _("None"),
                ),
                author_id=self.env.user.partner_id.id,
            )

        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Revaluation Saved"),
                "message": _(
                    "Marks for %(student)s in %(subject)s have been updated.",
                    student=self.student_name,
                    subject=self.subject_id.name,
                ),
                "type": "success",
                "sticky": False,
                "next": {"type": "ir.actions.act_window_close"},
            },
        }
