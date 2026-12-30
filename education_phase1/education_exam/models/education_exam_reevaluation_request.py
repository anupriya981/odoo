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
"""Exam Revaluation Requests.

Students submit revaluation requests from the portal.
Administrators review requests with approve / reject actions.
Approved requests enable re-evaluation and marks updating.
"""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class EducationExamReevaluationRequest(models.Model):
    """Revaluation request submitted by student for an exam subject result."""

    _name = "education.exam.reevaluation.request"
    _description = "Exam Revaluation Request"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "create_date desc, id desc"
    _rec_name = "display_name"

    # ── 1. Basic Fields ───────────────────────────────────────────────────
    name = fields.Char(
        string="Request Reference",
        readonly=True,
        copy=False,
        default="New",
        help="Reference of the request, generated automatically.",
    )
    request_date = fields.Datetime(
        string="Request Date",
        default=fields.Datetime.now,
        readonly=True,
        help="Date and time the request was submitted.",
    )
    review_date = fields.Datetime(
        string="Reviewed On",
        readonly=True,
        help="Date and time the request was approved or rejected.",
    )
    state = fields.Selection(
        selection=[
            ("pending", "Pending"),
            ("approved", "Approved"),
            ("revaluated", "Re-evaluated"),
            ("rejected", "Rejected"),
        ],
        string="Status",
        default="pending",
        required=True,
        tracking=True,
        index=True,
        help="Pending until reviewed, then Approved (marks can be revised) "
             "and Re-evaluated once the new marks are saved, or Rejected.",
    )
    reason = fields.Text(
        string="Reason for Revaluation",
        required=True,
        tracking=True,
        help="Why the student asks for this paper to be re-evaluated.",
    )
    admin_notes = fields.Text(
        string="Admin Remarks",
        tracking=True,
        help="Internal remarks of the person reviewing the request.",
    )

    # ── 2. Relational Fields ──────────────────────────────────────────────
    result_id = fields.Many2one(
        comodel_name="education.exam.result",
        string="Exam Result",
        required=True,
        ondelete="cascade",
        index=True,
        tracking=True,
        help="The result line the student wants re-evaluated.",
    )
    reviewed_by_id = fields.Many2one(
        comodel_name="res.users",
        string="Reviewed By",
        readonly=True,
        tracking=True,
        help="User who approved or rejected the request.",
    )

    # ── 3. Related Fields ─────────────────────────────────────────────────
    enrollment_id = fields.Many2one(
        comodel_name="education.enrollment",
        string="Student",
        related="result_id.enrollment_id",
        store=True,
        readonly=True,
        index=True,
        help="Student who submitted the request, taken from the result.",
    )
    exam_id = fields.Many2one(
        comodel_name="education.exam",
        string="Examination",
        related="result_id.exam_id",
        store=True,
        readonly=True,
        index=True,
        help="Examination of the result being challenged.",
    )
    class_id = fields.Many2one(
        comodel_name="education.class",
        string="Class",
        related="result_id.class_id",
        store=True,
        readonly=True,
        help="Class of the student, taken from the result.",
    )
    subject_id = fields.Many2one(
        comodel_name="education.subject",
        string="Subject",
        related="result_id.subject_id",
        store=True,
        readonly=True,
        help="Subject of the result being challenged.",
    )
    student_name = fields.Char(
        string="Student Name",
        related="result_id.student_name",
        store=True,
        readonly=True,
        help="Name of the student, taken from the result.",
    )
    grade = fields.Char(
        string="Grade",
        related="result_id.grade",
        store=True,
        readonly=True,
        help="Grade on the result at the time of the request.",
    )
    current_marks = fields.Float(
        string="Original Marks",
        related="result_id.marks_obtained",
        store=True,
        readonly=True,
        help="Marks on the result before any revision.",
    )
    max_marks = fields.Float(
        string="Max Marks",
        related="result_id.max_marks",
        store=True,
        readonly=True,
        help="Maximum marks of the paper.",
    )
    result_state = fields.Selection(
        related="result_id.state",
        string="Result State",
        readonly=True,
        help="Whether the result is still a draft or already published.",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="enrollment_id.company_id",
        help="Institution of the student, taken from the enrollment.",
    )

    # ── 4. Computed Fields ────────────────────────────────────────────────
    display_name = fields.Char(
        string="Display Name",
        compute="_compute_display_name",
        store=True,
        help="Name used for this request in lists and links.",
    )

    # ── 5. SQL Constraints ────────────────────────────────────────────────
    _sql_constraints = [
        (
            "unique_pending_reevaluation_per_result",
            "CHECK(1=1)",
            "A revaluation request is already recorded.",
        ),
    ]
    _name_unique = models.Constraint(
        "UNIQUE(name, company_id)",
        "Request reference must be unique"
    )

    # ── 6. CRUD Overrides ─────────────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        """Create requests and number them with the company sequence."""
        sequence = self.env["ir.sequence"].sudo().search(
            [("code", "=", "education.exam.reevaluation.request"),
             ("company_id", "=", self.env.company.id)])
        if not sequence:
            sequence.sudo().create({
                "code": "education.exam.reevaluation.request",
                "name": "Exam Revaluation Request",
                "prefix": "REV/%(year)s/",
                "padding": 5,
                "number_increment": 1,
                "number_next": 1,
                "company_id": self.env.company.id,
            })
        for vals in vals_list:
            if vals.get("result_id"):
                result = self.env["education.exam.result"].browse(
                    vals["result_id"])
                if (result.exists() and result.exam_id and
                        result.exam_id.state == "closed"):
                    raise ValidationError(
                        _("Revaluation requests cannot be submitted for a "
                          "closed examination.")
                    )
            if vals.get("name", "New") == "New":
                vals["name"] = (
                        sequence.next_by_code(
                            "education.exam.reevaluation.request")
                        or "New"
                )
        return super().create(vals_list)

    # ── 7. Compute Methods ────────────────────────────────────────────────
    @api.depends("student_name", "subject_id", "name")
    def _compute_display_name(self):
        """Display name: reference, student and subject of the request."""
        for rec in self:
            rec.display_name = (f"{rec.name} — {rec.student_name or '?'}"
                                f" ({rec.subject_id.name or '?'})")

    # ── 8. Constrains Methods ─────────────────────────────────────────────
    @api.constrains("result_id")
    def _check_exam_not_closed(self):
        """No revaluation request can be made for a closed exam."""
        for rec in self:
            if (rec.result_id and rec.result_id.exam_id and
                    rec.result_id.exam_id.state == "closed"):
                raise ValidationError(
                    _("Revaluation requests cannot be submitted for a closed "
                      "examination.")
                )

    # ── 9. Action Methods ─────────────────────────────────────────────────
    def action_approve(self):
        """Approve revaluation request and reset result to draft for mark
        re-entry."""
        for rec in self:
            if rec.state != "pending":
                continue
            rec.write({
                "state": "approved",
                "reviewed_by_id": self.env.uid,
                "review_date": fields.Datetime.now(),
            })
            # Put result back to draft so teacher/admin can update marks
            rec.result_id.write({"state": "draft"})
            # Audit log entry
            self.env["education.exam.result.history"].sudo().create({
                "result_id": rec.result_id.id,
                "old_marks": rec.result_id.marks_obtained,
                "new_marks": rec.result_id.marks_obtained,
                "changed_by_id": self.env.uid,
                "change_date": fields.Datetime.now(),
                "reason": _("[REVALUATION APPROVED] %s", rec.reason or ""),
            })
            rec.message_post(
                body=_(
                    "Revaluation request approved. Result unlocked for mark "
                    "entry.")
            )

    def action_reject(self):
        """Open rejection wizard to specify reason, or reject if reason
        provided in context."""
        if not self.env.user.has_group(
                "education_core.group_education_admin"):
            raise AccessError(
                _("Only administrators can reject revaluation requests."))

        if len(self) == 1 and not self.env.context.get("skip_wizard"):
            return {
                "type": "ir.actions.act_window",
                "name": _("Reject Revaluation Request"),
                "res_model": "education.exam.reevaluation.reject",
                "view_mode": "form",
                "target": "new",
                "context": {
                    "default_request_id": self.id,
                    "default_rejection_reason": self.admin_notes or "",
                },
            }

        reason_text = self.env.context.get("rejection_reason") or _(
            "Request rejected by administrator.")
        for rec in self:
            if rec.state != "pending":
                continue
            rec.write({
                "state": "rejected",
                "admin_notes": rec.admin_notes or reason_text,
                "reviewed_by_id": self.env.uid,
                "review_date": fields.Datetime.now(),
            })
            rec.message_post(
                body=_("Revaluation request rejected. Remarks: %s",
                       rec.admin_notes or reason_text)
            )

    def action_revaluate(self):
        """Open the mark entry wizard for this request's exam and class."""
        self.ensure_one()
        return self.result_id.action_revaluate()

    def action_publish_result(self):
        """Publish / re-publish the result after re-evaluation and mark
        request as revaluated."""
        if not self.env.user.has_group(
                "education_core.group_education_admin"):
            raise AccessError(
                _("Only administrators can publish examination results."))
        for rec in self:
            rec.result_id.action_publish()
            rec.write({"state": "revaluated"})
            rec.message_post(
                body=_(
                    "Revaluation completed and updated examination result "
                    "published.")
            )
