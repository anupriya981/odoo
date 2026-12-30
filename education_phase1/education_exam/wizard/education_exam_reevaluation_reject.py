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
"""Revaluation Rejection Reason Popup Wizard.

Prompts the administrator to specify a mandatory reason/remarks when rejecting
a student revaluation request, which is recorded in chatter and shown to the
student.
"""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


class EducationExamReevaluationReject(models.TransientModel):
    """Wizard to record rejection reason for re-evaluation request."""

    _name = "education.exam.reevaluation.reject"
    _description = "Reject Revaluation Request Wizard"

    # ── 1. Basic Fields ───────────────────────────────────────────────────
    rejection_reason = fields.Text(
        string="Rejection Reason",
        required=True,
        help="Provide the reason for rejection. This will be shown to the "
             "student on the portal.",
    )

    # ── 2. Relational Fields ──────────────────────────────────────────────
    request_id = fields.Many2one(
        comodel_name="education.exam.reevaluation.request",
        string="Revaluation Request",
        required=True,
        readonly=True,
        help="Revaluation request being rejected.",
    )

    # ── 3. Related Fields ─────────────────────────────────────────────────
    student_name = fields.Char(
        string="Student Name",
        related="request_id.student_name",
        readonly=True,
        help="Name of the student who made the request.",
    )
    exam_id = fields.Many2one(
        comodel_name="education.exam",
        string="Examination",
        related="request_id.exam_id",
        readonly=True,
        help="Examination of the result.",
    )
    subject_id = fields.Many2one(
        comodel_name="education.subject",
        string="Subject",
        related="request_id.subject_id",
        readonly=True,
        help="Subject of the result.",
    )
    student_reason = fields.Text(
        string="Student Request Reason",
        related="request_id.reason",
        readonly=True,
        help="Reason the student gave for asking for a re-evaluation.",
    )

    # ── 4. Action Methods ─────────────────────────────────────────────────
    def action_confirm_reject(self):
        """Confirm rejection with mandatory admin reason."""
        self.ensure_one()
        if not self.env.user.has_group(
                "education_core.group_education_admin"):
            raise AccessError(
                _("Only administrators can reject revaluation requests."))

        reason_text = (self.rejection_reason or "").strip()
        if not reason_text:
            raise ValidationError(
                _("Please provide a reason for rejecting this revaluation "
                  "request.")
            )

        request_rec = self.request_id
        if request_rec.state != "pending":
            raise UserError(
                _("Only pending revaluation requests can be rejected."))

        request_rec.write({
            "state": "rejected",
            "admin_notes": reason_text,
            "reviewed_by_id": self.env.uid,
            "review_date": fields.Datetime.now(),
        })

        request_rec.message_post(
            body=_(
                "Revaluation request rejected by %(user)s. "
                "Reason: %(reason)s",
                user=self.env.user.name,
                reason=reason_text,
            ),
            author_id=self.env.user.partner_id.id,
        )

        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Revaluation Rejected"),
                "message": _(
                    "The revaluation request for %(student)s (%(subject)s) "
                    "has been rejected.",
                    student=self.student_name,
                    subject=self.subject_id.name,
                ),
                "type": "warning",
                "sticky": False,
                "next": {"type": "ir.actions.act_window_close"},
            },
        }
