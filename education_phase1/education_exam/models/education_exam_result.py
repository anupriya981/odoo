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
"""Exam Results & Mark Audit History (S4-T04, S4-T05).

One result record per student per subject per exam event.
Grade, percentage, pass/fail, and class rank are all computed fields.
Every marks alteration is recorded in education.exam.result.history.
"""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

# ── Grade Helper ──────────────────────────────────────────

GRADE_THRESHOLDS = {
    90: "A+",
    80: "A",
    70: "B",
    60: "C",
    50: "D",
}


def _compute_grade(percentage):
    """Return letter grade from percentage score."""
    for threshold, grade in GRADE_THRESHOLDS.items():
        if percentage >= threshold:
            return grade
    return "F"


class EducationExamResult(models.Model):
    """Single exam result: one student, one subject, one exam."""

    _name = "education.exam.result"
    _description = "Exam Result"
    _order = "exam_id, class_id, student_name"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _rec_name = "display_name"

    # ── 1. Basic Fields ─────────────────────────────────────────────
    marks_obtained = fields.Float(
        string="Marks Obtained",
        default=0.0,
        tracking=True,
        help="Marks scored by the student. It cannot be negative or higher "
             "than the maximum marks, and is ignored when the student is "
             "absent.",
    )
    max_marks = fields.Float(
        string="Max Marks",
        required=True,
        default=100.0,
        help="Maximum marks of the paper.",
    )
    pass_marks = fields.Float(
        string="Pass Marks",
        required=True,
        default=40.0,
        help="Minimum marks the student needs to pass this paper.",
    )
    absent = fields.Boolean(
        string="Absent",
        default=False,
        help="Check if student was absent for this paper.",
    )
    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("published", "Published"),
        ],
        string="Status",
        default="draft",
        required=True,
        tracking=True,
        help="Draft results are work in progress. Published results are "
             "final; later changes are recorded in the change history.",
    )
    published_at = fields.Datetime(
        string="Published Date",
        readonly=True,
        copy=False,
        index=True,
        help="Date and time this result was published. Set automatically.",
    )

    # ── 2. Relational Fields ────────────────────────────────────────
    exam_id = fields.Many2one(
        comodel_name="education.exam",
        string="Exam",
        required=True,
        ondelete="cascade",
        index=True,
        help="Examination this result belongs to.",
    )
    enrollment_id = fields.Many2one(
        comodel_name="education.enrollment",
        string="Student",
        required=True,
        ondelete="restrict",
        index=True,
        help="Student the result belongs to. A student has one result per "
             "subject in an exam.",
    )
    subject_id = fields.Many2one(
        comodel_name="education.subject",
        string="Subject",
        required=True,
        ondelete="restrict",
        index=True,
        help="Subject of the paper.",
    )
    history_ids = fields.One2many(
        comodel_name="education.exam.result.history",
        inverse_name="result_id",
        string="Change History",
        help="Log of every change of marks: old and new marks, who changed "
             "them and why.",
    )
    reevaluation_ids = fields.One2many(
        comodel_name="education.exam.reevaluation.request",
        inverse_name="result_id",
        string="Revaluation Requests",
        help="Revaluation requests raised for this result.",
    )

    # ── 3. Related Fields ───────────────────────────────────────────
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
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Company",
        related="exam_id.company_id",
        store=True,
        readonly=True,
        help="Institution this result belongs to, taken from the exam.",
    )

    # ── 4. Computed Fields ──────────────────────────────────────────
    display_name = fields.Char(
        string="Display Name",
        compute="_compute_display_name",
        store=True,
        help="Name used for this result in lists and links.",
    )
    percentage = fields.Float(
        string="Percentage (%)",
        compute="_compute_grade_fields",
        store=True,
        digits=(5, 2),
        help="Marks obtained as a percentage of the maximum marks. Zero when "
             "the student is absent.",
    )
    grade = fields.Char(
        string="Grade",
        compute="_compute_grade_fields",
        store=True,
        help="Grade from the exam's grading system for this percentage. 'AB' "
             "when the student is absent.",
    )
    grade_point = fields.Float(
        string="Grade Point",
        compute="_compute_grade_fields",
        store=True,
        digits=(4, 2),
        help="Grade point of the grade level the percentage falls into.",
    )
    grade_remarks = fields.Char(
        string="Remarks",
        compute="_compute_grade_fields",
        store=True,
        help="Remark of the grade level, e.g. 'Excellent'. 'Absent' when the "
             "student is absent.",
    )
    pass_fail = fields.Selection(
        selection=[
            ("pass", "Pass"),
            ("fail", "Fail"),
            ("absent", "Absent"),
        ],
        string="Result",
        compute="_compute_grade_fields",
        store=True,
        help="Pass or Fail according to the grade level reached, or Absent "
             "when the student did not attend.",
    )
    rank = fields.Integer(
        string="Rank",
        compute="_compute_rank",
        store=True,
        help="Rank within the same exam, class and subject.",
    )
    history_count = fields.Integer(
        string="History Count",
        compute="_compute_history_count",
        help="Number of changes recorded in the change history.",
    )
    reevaluation_count = fields.Integer(
        string="Revaluations",
        compute="_compute_reevaluation_count",
        help="Number of revaluation requests raised for this result.",
    )
    has_approved_reevaluation = fields.Boolean(
        string="Approved for Revaluation",
        compute="_compute_reevaluation_status",
        help="Ticked when a revaluation request for this result has been "
             "approved, so its marks can be revised.",
    )
    latest_reevaluation_state = fields.Selection(
        selection=[
            ("pending", "Pending"),
            ("approved", "Approved"),
            ("revaluated", "Re-evaluated"),
            ("rejected", "Rejected"),
        ],
        string="Revaluation Status",
        compute="_compute_reevaluation_status",
        help="Status of the most recent revaluation request for this result.",
    )

    # ── 5. SQL Constraints ──────────────────────────────────────────
    _exam_enrollment_subject_uniq = models.Constraint(
        "UNIQUE(exam_id, enrollment_id, subject_id)",
        "A result for this student and subject already exists in this exam.",
    )

    # ── 6. CRUD Overrides ───────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        """Create results, stamping the publication time of published ones."""
        now = fields.Datetime.now()
        for vals in vals_list:
            if vals.get("state") == "published" and not vals.get(
                    "published_at"):
                vals["published_at"] = now
        return super().create(vals_list)

    def write(self, vals):
        """Write results and log every change of marks in the history.

        The change reason comes from ``_change_reason`` in the values or from
        the ``change_reason`` context key.
        """
        if vals.get("state") == "published" and not vals.get("published_at"):
            vals["published_at"] = fields.Datetime.now()
        change_reason = vals.pop("_change_reason", None) or (
            self.env.context.get("change_reason", ""))
        if "marks_obtained" in vals:
            for rec in self:
                old = rec.marks_obtained
                new = vals["marks_obtained"]
                if old != new:
                    self.env["education.exam.result.history"].sudo().create({
                        "result_id": rec.id,
                        "old_marks": old,
                        "new_marks": new,
                        "changed_by_id": self.env.uid,
                        "change_date": fields.Datetime.now(),
                        "reason": change_reason or "",
                    })
        return super().write(vals)

    # ── 7. Compute Methods ──────────────────────────────────────────
    @api.depends("student_name", "subject_id", "exam_id")
    def _compute_display_name(self):
        """Display name: student and subject of the result."""
        for rec in self:
            rec.display_name = (
                f"{rec.student_name or '?'} / {rec.subject_id.name or '?'}"
            )

    @api.depends("marks_obtained", "max_marks", "pass_marks", "absent",
                 "exam_id.grade_system_id")
    def _compute_grade_fields(self):
        """Compute percentage, grade, grade point, remarks and pass or fail.
        """
        grade_system_model = self.env["education.exam.grade.system"]
        for rec in self:
            if rec.absent:
                rec.percentage = 0.0
                rec.grade = "AB"
                rec.grade_point = 0.0
                rec.grade_remarks = "Absent"
                rec.pass_fail = "absent"
                continue

            pct = (
                    rec.marks_obtained / rec.max_marks * 100) if (
                rec.max_marks) else 0.0
            rec.percentage = pct

            scale = rec.exam_id.grade_system_id
            if not scale:
                domain = [("is_default", "=", True)]
                if rec.company_id:
                    domain = [
                        ("is_default", "=", True),
                        "|",
                        ("company_id", "=", rec.company_id.id),
                        ("company_id", "=", False),
                    ]
                scale = grade_system_model.search(domain, limit=1)
                if not scale:
                    scale = grade_system_model.search([], limit=1)

            if scale:
                info = scale.get_grade_info(pct)
                rec.grade = info["grade"]
                rec.grade_point = info["grade_point"]
                rec.grade_remarks = info["description"]
                rec.pass_fail = (
                    "pass"
                    if rec.marks_obtained >= rec.pass_marks and info[
                        "pass_fail"] == "pass"
                    else "fail"
                )
            else:
                rec.grade = _compute_grade(pct)
                rec.grade_point = (
                    4.0 if pct >= 90
                    else (3.7 if pct >= 80
                          else (3.0 if pct >= 70
                                else (2.0 if pct >= 60
                                      else (1.0 if pct >= 50 else 0.0))))
                )
                rec.grade_remarks = (
                    "Outstanding" if pct >= 90
                    else ("Excellent" if pct >= 80
                          else ("Very Good" if pct >= 70
                                else ("Good" if pct >= 60
                                      else (
                        "Satisfactory" if pct >= 50 else "Fail"))))
                )
                rec.pass_fail = "pass" if (rec.marks_obtained >=
                                           rec.pass_marks) else "fail"

    @api.depends("exam_id", "class_id", "subject_id", "marks_obtained",
                 "absent")
    def _compute_rank(self):
        """Rank within exam + class + subject, highest marks = rank 1."""
        groups = {}
        for rec in self:
            key = (rec.exam_id.id, rec.class_id.id, rec.subject_id.id)
            groups.setdefault(key, []).append(rec)

        for _key, records in groups.items():
            sorted_recs = sorted(
                records,
                key=lambda r: (-r.marks_obtained if not r.absent else -9999),
            )
            rank = 1
            for r in sorted_recs:
                r.rank = rank if not r.absent else 0
                rank += 1

    @api.depends("history_ids")
    def _compute_history_count(self):
        """Count the logged changes of marks of each result."""
        for rec in self:
            rec.history_count = len(rec.history_ids)

    @api.depends("reevaluation_ids")
    def _compute_reevaluation_count(self):
        """Count the revaluation requests of each result."""
        for rec in self:
            rec.reevaluation_count = len(rec.reevaluation_ids)

    @api.depends("reevaluation_ids", "reevaluation_ids.state")
    def _compute_reevaluation_status(self):
        """Latest request status and whether a request is approved."""
        for rec in self:
            latest = rec.reevaluation_ids.sorted(key=lambda r: r.id,
                                                 reverse=True)[:1]
            rec.latest_reevaluation_state = latest.state if latest else False
            rec.has_approved_reevaluation = any(
                r.state == "approved" for r in rec.reevaluation_ids)

    # ── 8. Constrains Methods ───────────────────────────────────────
    @api.constrains("marks_obtained", "max_marks")
    def _check_marks(self):
        """Marks cannot be negative or higher than the maximum marks."""
        for rec in self:
            if not rec.absent:
                if rec.marks_obtained < 0:
                    raise ValidationError(
                        _("Marks obtained cannot be negative."))
                if rec.marks_obtained > rec.max_marks:
                    raise ValidationError(
                        _(
                            "Marks obtained (%.1f) cannot exceed max marks ("
                            "%.1f) for %s — %s.",
                            rec.marks_obtained,
                            rec.max_marks,
                            rec.student_name,
                            rec.subject_id.name,
                        )
                    )

    # ── 9. Action Methods ───────────────────────────────────────────
    def action_request_reevaluation(self):
        """Open the re-evaluation request wizard for this result."""
        self.ensure_one()
        if self.exam_id and self.exam_id.state == "closed":
            raise ValidationError(
                _("Re-evaluation cannot be requested for a closed "
                  "examination.")
            )
        existing_approved = self.reevaluation_ids.filtered(
            lambda r: r.state == "approved")
        if existing_approved:
            raise ValidationError(
                _("A re-evaluation is already approved and in progress for "
                  "this result.")
            )
        return {
            "type": "ir.actions.act_window",
            "name": _("Request Re-evaluation"),
            "res_model": "education.exam.reevaluation",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_result_id": self.id,
            },
        }

    def action_revaluate(self):
        """Open the dedicated revaluation mark update wizard for this
        result."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Revaluate Marks — %s", self.subject_id.name),
            "res_model": "education.exam.result.revaluate",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_result_id": self.id,
                "default_new_marks": self.marks_obtained,
                "default_absent": self.absent,
            },
        }

    def action_publish(self):
        """Publish or re-publish result after revaluation and mark approved
        requests as revaluated."""
        if not self.env.user.has_group(
                "education_core.group_education_admin"):
            raise AccessError(
                _("Only administrators can publish examination results."))
        self.write({
            "state": "published",
            "published_at": fields.Datetime.now(),
        })
        self.reevaluation_ids.filtered(lambda r: r.state == "approved").write(
            {"state": "revaluated"})

    def action_view_reevaluations(self):
        """Open the revaluation requests of the result."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Revaluation Requests"),
            "res_model": "education.exam.reevaluation.request",
            "view_mode": "list,form",
            "domain": [("result_id", "=", self.id)],
            "context": {"default_result_id": self.id},
        }


class EducationExamResultHistory(models.Model):
    """Audit log — every marks change is recorded here (S4-T06)."""

    _name = "education.exam.result.history"
    _description = "Exam Result Change History"
    _order = "change_date desc, id desc"

    # ── 1. Basic Fields ─────────────────────────────────────────────
    old_marks = fields.Float(
        string="Old Marks",
        help="Marks before the change.",
    )
    new_marks = fields.Float(
        string="New Marks",
        help="Marks after the change.",
    )
    change_date = fields.Datetime(
        string="Changed On",
        default=fields.Datetime.now,
        help="Date and time the marks were changed.",
    )
    reason = fields.Text(
        string="Reason / Note",
        help="Why the marks were changed.",
    )

    # ── 2. Relational Fields ────────────────────────────────────────
    result_id = fields.Many2one(
        comodel_name="education.exam.result",
        string="Result",
        required=True,
        ondelete="cascade",
        index=True,
        help="Result whose marks were changed.",
    )
    changed_by_id = fields.Many2one(
        comodel_name="res.users",
        string="Changed By",
        help="User who changed the marks.",
    )

    # ── 3. Computed Fields ──────────────────────────────────────────
    delta = fields.Float(
        string="Change",
        compute="_compute_delta",
        store=True,
        help="New marks minus old marks. Negative when the marks were "
             "reduced.",
    )

    # ── 4. Compute Methods ──────────────────────────────────────────
    @api.depends("old_marks", "new_marks")
    def _compute_delta(self):
        """Difference between the new and the old marks."""
        for rec in self:
            rec.delta = rec.new_marks - rec.old_marks
