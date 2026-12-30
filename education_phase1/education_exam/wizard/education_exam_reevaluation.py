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
"""Re-evaluation Request Wizard (S4-T06).

Enables students and administrators to submit a formal mark re-check
request for a specific exam result record.
"""
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class EducationExamReevaluation(models.TransientModel):
    """Wizard for requesting exam result re-evaluation."""

    _name = "education.exam.reevaluation"
    _description = "Re-evaluation Request"

    # ── 1. Basic Fields ─────────────────────────────────────────────
    reason = fields.Text(
        string="Reason for Re-evaluation",
        required=True,
        help="Explain why this result should be re-evaluated.",
    )

    # ── 2. Relational Fields ────────────────────────────────────────
    result_id = fields.Many2one(
        comodel_name="education.exam.result",
        string="Result",
        required=True,
        readonly=True,
        help="The result line to be re-evaluated.",
    )

    # ── 3. Related Fields ───────────────────────────────────────────
    student_name = fields.Char(
        string="Student Name",
        related="result_id.student_name",
        readonly=True,
        help="Name of the student.",
    )
    subject_id = fields.Many2one(
        comodel_name="education.subject",
        string="Subject",
        related="result_id.subject_id",
        readonly=True,
        help="Subject of the result.",
    )
    current_marks = fields.Float(
        string="Current Marks",
        related="result_id.marks_obtained",
        readonly=True,
        help="Marks currently recorded on the result.",
    )

    # ── 4. Constrains Methods ───────────────────────────────────────
    @api.constrains("reason")
    def _check_reason(self):
        """The reason needs at least 10 characters."""
        for rec in self:
            if rec.reason and len(rec.reason.strip()) < 10:
                raise ValidationError(
                    _("Please provide a meaningful reason (at least 10 "
                      "characters).")
                )

    # ── 5. Action Methods ───────────────────────────────────────────
    def action_submit(self):
        """Create approved re-evaluation request, unlock result to draft,
        and log history."""
        self.ensure_one()
        result = self.result_id
        if result.exam_id and result.exam_id.state == "closed":
            raise ValidationError(
                _("Re-evaluation cannot be requested for a closed "
                  "examination.")
            )

        existing_approved = self.env[
            "education.exam.reevaluation.request"].search([
            ("result_id", "=", result.id),
            ("state", "=", "approved"),
        ], limit=1)
        if existing_approved:
            raise ValidationError(
                _("A re-evaluation is already approved and in progress for "
                  "this subject result.")
            )

        existing_pending = self.env[
            "education.exam.reevaluation.request"].search([
            ("result_id", "=", result.id),
            ("state", "=", "pending"),
        ], limit=1)

        if existing_pending:
            existing_pending.action_approve()
            if self.reason:
                existing_pending.message_post(
                    body=_("Admission officer note: %s", self.reason.strip())
                )
            req = existing_pending
        else:
            # Create revaluation request record directly in 'approved' state
            req = self.env[
                "education.exam.reevaluation.request"].sudo().create({
                "result_id": result.id,
                "reason": self.reason.strip(),
                "state": "approved",
                "reviewed_by_id": self.env.uid,
                "review_date": fields.Datetime.now(),
            })

            # Reset result to draft so teacher/admin can update marks
            result.write({"state": "draft"})

            # Audit log entry in result history
            self.env["education.exam.result.history"].sudo().create({
                "result_id": result.id,
                "old_marks": result.marks_obtained,
                "new_marks": result.marks_obtained,
                "changed_by_id": self.env.uid,
                "change_date": fields.Datetime.now(),
                "reason": _("[RE-EVALUATION APPROVED] %s",
                            self.reason.strip()),
            })

            req.message_post(
                body=_(
                    "Re-evaluation request submitted and approved by %s. "
                    "Result unlocked for mark entry.",
                    self.env.user.name,
                )
            )

        if result.exam_id:
            result.exam_id.sudo().message_post(
                body=_(
                    "Re-evaluation requested and approved for %(student)s — "
                    "%(subject)s. Reason: %(reason)s",
                    student=result.student_name,
                    subject=result.subject_id.name,
                    reason=self.reason,
                ),
                author_id=self.env.user.partner_id.id,
            )

        return {
            "type": "ir.actions.act_window",
            "name": _("Result"),
            "res_model": "education.exam.result",
            "res_id": result.id,
            "view_mode": "form",
            "target": "current",
        }
