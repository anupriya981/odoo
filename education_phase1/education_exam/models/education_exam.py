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
"""Exam scheduling (S4-T01).

Header record for an examination event.
Holds dates, linked classes, subject schedule lines, seating, invigilators
and a state machine: draft -> scheduled -> ongoing -> result_published ->
closed.
"""
from email.policy import default

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


class EducationExam(models.Model):
    """Exam header — one exam event (e.g. Mid-Term Nov 2026)."""

    _name = "education.exam"
    _description = "Examination"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date_from desc, id desc"

    # ── 1. Basic Fields ───────────────────────────────────────────────────
    name = fields.Char(
        string="Exam Name",
        tracking=True,
        copy=False,
        help="Name of the examination, e.g. 'Mid-Term November 2026'. Shown "
             "on kanban cards, hall tickets and results.",
    )
    code = fields.Char(
        string="Exam Code",
        readonly=True,
        copy=False,
        default="New",
        help="Reference number generated automatically when the exam is "
             "saved. Unique per institution.",
    )
    exam_type = fields.Selection(
        selection=[
            ("unit_test", "Unit Test"),
            ("mid_term", "Mid-Term"),
            ("final", "Final Exam"),
            ("practical", "Practical"),
            ("supplementary", "Supplementary"),
        ],
        string="Exam Type",
        required=True,
        default="unit_test",
        tracking=True,
        help="Kind of examination. It sets the colour of the exam name on "
             "the kanban board and is used to group exams in reports.",
    )
    is_paid_exam = fields.Boolean(
        string="Paid Examination",
        copy=False,
        help="Check this if the exam requires an exam fee.",
        default=False,
    )
    exam_fee = fields.Float(
        string="Exam Fee",
        help="Cost of attending the examination.",
        copy=False,
    )
    hall_ticket = fields.Boolean(
        string="Hall Ticket",
        help="Check this if candidates require a hall ticket to attend the "
             "examination.",
        default=False,
    )
    date_from = fields.Date(
        string="Start Date",
        required=True,
        help="First day of the examination period.",
    )
    date_to = fields.Date(
        string="End Date",
        required=True,
        help="Last day of the examination period. It cannot be earlier than "
             "the start date.",
    )
    published_at = fields.Datetime(
        string="Results Published Date",
        readonly=True,
        copy=False,
        tracking=True,
        help="Date and time the results of this exam were published. Set "
             "automatically.",
    )
    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("scheduled", "Scheduled"),
            ("ongoing", "Ongoing"),
            ("valuation", "Valuation"),
            ("result_published", "Results Published"),
            ("closed", "Closed"),
        ],
        string="Status",
        default="draft",
        required=True,
        tracking=True,
        help="Stage of the exam: Draft, Scheduled, Ongoing, Valuation, "
             "Results Published or Closed. It moves with the workflow "
             "buttons, and the kanban board is grouped by it.",
    )
    notes = fields.Text(
        string="Instructions / Notes",
        help="Instructions or remarks about this examination, e.g. rules or "
             "materials allowed.",
    )

    # ── 2. Relational Fields ──────────────────────────────────────────────
    academic_year_id = fields.Many2one(
        comodel_name="education.academic.year",
        string="Academic Year",
        default=lambda self: self.env[
            'education.academic.year'].get_current_year(),
        required=True,
        index=True,
        help="Academic year the exam belongs to. Defaults to the current "
             "academic year.",
    )
    grade_system_id = fields.Many2one(
        comodel_name="education.exam.grade.system",
        string="Grading System",
        required=True,
        default=lambda self: self.env[
            'education.exam.grade.system'].get_default_grade_system(),
        help="Grading system scale to evaluate results for this examination.",
    )
    subject_line_ids = fields.One2many(
        comodel_name="education.exam.paper",
        inverse_name="exam_id",
        string="Subject Schedule",
        help="Papers of this exam: subject, date, start time, duration, "
             "marks and exam hall.",
    )
    seating_ids = fields.One2many(
        comodel_name="education.exam.seating",
        inverse_name="exam_id",
        string="Seating Plan",
        help="Seat plan: the exam hall and seat number assigned to each "
             "student.",
    )
    invigilator_ids = fields.One2many(
        comodel_name="education.exam.invigilator",
        inverse_name="exam_id",
        string="Invigilators",
        help="Faculty members supervising the exam halls on the exam dates.",
    )
    result_ids = fields.One2many(
        comodel_name="education.exam.result",
        inverse_name="exam_id",
        string="Results",
        copy=False,
        help="Marks and grades entered for every student and subject of this "
             "exam.",
    )
    invoice_ids = fields.One2many(
        comodel_name="account.move",
        inverse_name="exam_id",
        string="Invoices",
        copy=False,
        help="Customer invoices raised for this exam (exam fees).",
    )
    class_ids = fields.Many2many(
        comodel_name="education.class",
        relation="education_exam_class_rel",
        column1="exam_id",
        column2="class_id",
        string="Classes",
        help="Classes whose students sit this exam. Only subjects taught to "
             "these classes can be scheduled.",
    )
    registered_enrollment_ids = fields.Many2many(
        comodel_name="education.enrollment",
        relation="education_exam_enrollment_rel",
        column1="exam_id",
        column2="enrollment_id",
        string="Registered Students",
        copy=False,
        help="Students registered for this paid exam. A student is added "
             "when the exam fee invoice is generated.",
    )

    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="academic_year_id.company_id",
        help="Institution this exam belongs to, taken from the academic "
             "year.",
    )

    # ── 3. Computed Fields ────────────────────────────────────────────────
    subject_count = fields.Integer(
        string="Subjects",
        compute="_compute_counts",
        help="Number of papers scheduled in this exam.",
    )
    seating_count = fields.Integer(
        string="Seats Assigned",
        compute="_compute_counts",
        help="Number of students who have a seat assigned.",
    )
    result_count = fields.Integer(
        string="Results",
        compute="_compute_counts",
        help="Number of result lines (student and subject) recorded for this "
             "exam.",
    )
    invoice_count = fields.Integer(
        string="Invoices",
        compute="_compute_invoice_count",
        help="Number of exam fee invoices linked to this exam.",
    )
    enrollment_count = fields.Integer(
        string="Enrollments",
        compute="_compute_invoice_count",
        help="Number of students registered for this exam.",
    )

    # ── 4. Company & System Fields ────────────────────────────────────────

    _code_unique = models.Constraint(
        "UNIQUE(code, company_id)",
        "Exam Code must be unique.",
    )

    # ── 5. CRUD Overrides ─────────────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        """Create exams and give each a code from the company sequence."""
        sequence = self.env["ir.sequence"].sudo().search(
            [("code", "=", "education.exam"),
             ("company_id", "=", self.env.company.id)])
        if not sequence:
            sequence.sudo().create({
                "code": "education.exam",
                "name": "Examination Code",
                "prefix": "EXAM/%(year)s/",
                "padding": 5,
                "number_increment": 1,
                "number_next": 1,
                "company_id": self.env.company.id,
            })
        for vals in vals_list:
            if vals.get("code", "New") == "New":
                vals["code"] = (
                        sequence.next_by_code("education.exam") or "New"
                )
        return super().create(vals_list)

    def copy_data(self, default=None):
        """Name a duplicated exam 'Copy of ...' unless a name is given."""
        default = dict(default or {})
        vals_list = super().copy_data(default=default)
        for rec, vals in zip(self, vals_list):
            if "name" not in default:
                vals["name"] = _("Copy of %s", rec.name or "")
        return vals_list

    # ── 6. Compute Methods ────────────────────────────────────────────────
    @api.depends("subject_line_ids", "seating_ids", "result_ids")
    def _compute_counts(self):
        """Count the papers, seats and results of each exam."""
        for rec in self:
            rec.subject_count = len(rec.subject_line_ids)
            rec.seating_count = len(rec.seating_ids)
            rec.result_count = len(rec.result_ids)

    @api.depends("invoice_ids", "registered_enrollment_ids")
    def _compute_invoice_count(self):
        """Count the invoices and the registered students of each exam."""
        for rec in self:
            rec.invoice_count = len(rec.invoice_ids)
            rec.enrollment_count = len(rec.registered_enrollment_ids)

    # ── 7. Constrains Methods ─────────────────────────────────────────────
    @api.constrains("date_from", "date_to")
    def _check_dates(self):
        """The end date cannot be before the start date."""
        for rec in self:
            if rec.date_from and rec.date_to and rec.date_to < rec.date_from:
                raise ValidationError(
                    _("End Date must be on or after Start Date.")
                )

    # ── 8. Onchange Methods ───────────────────────────────────────────────
    @api.onchange("is_paid_exam")
    def _onchange_is_paid_exam(self):
        """A paid exam requires a hall ticket."""
        self.hall_ticket = self.is_paid_exam

    # ── 9. Action Methods (Smart Buttons & Wizards) ───────────────────────
    def action_view_invoices(self):
        """Open the fee invoices of the exam."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Invoices"),
            "res_model": "account.move",
            "view_mode": "list,form",
            "domain": [
                ("id", "in", self.invoice_ids.ids),
                ("invoice_type", "=", "exam_fee"),
            ],
            "context": {
                "default_move_type": "out_invoice",
                "default_exam_id": self.id,
            },
        }

    def action_view_enrollments(self):
        """Open the students registered for the exam."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Enrollments"),
            "res_model": "education.enrollment",
            "view_mode": "list,form",
            "domain": [
                ("id", "in", self.registered_enrollment_ids.ids),
            ],
        }

    def action_view_seats(self):
        """Open the seat plan of the exam."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Seats"),
            "res_model": "education.exam.seating",
            "view_mode": "list,form",
            "domain": [("exam_id", "=", self.id)],
            "context": {"default_exam_id": self.id},
        }

    def action_enter_marks(self):
        """Open the wizard to enter the marks of the exam."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Enter Marks"),
            "res_model": "education.exam.mark.entry",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_exam_id": self.id,
                "default_class_ids": self.class_ids.ids,
                "default_"
                "default_class_id": self.class_ids[
                    0].id if self.class_ids else False,
            },
        }

    def action_print_results(self):
        """Open the wizard to print the results of the exam.

        A ``UserError`` is raised when no result has been entered.
        """
        self.ensure_one()
        if not self.result_ids:
            raise UserError(
                _("No results found for examination '%s'.", self.name))
        enrollments = [result.enrollment_id.id for result in self.result_ids]
        subjects = [result.subject_id.id for result in self.result_ids]
        return {
            "type": "ir.actions.act_window",
            "name": _("Print Results"),
            "res_model": "education.exam.result.print",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_exam_id": self.id,
                "default_enrollment_ids": enrollments,
                "default_subject_ids": subjects
            }
        }

    # ── 10. State Machine Actions ─────────────────────────────────────────
    def action_schedule(self):
        """Schedule the exam.

        The exam needs at least one paper and must be in Draft or Closed
        Registration.
        """
        self.ensure_one()
        if (not self.subject_line_ids or self.state not in
                ("draft", "closed_registration")):
            raise UserError(
                _("Add at least one subject before scheduling exam '%s'.",
                  self.name)
            )
        self.write({"state": "scheduled"})

    def action_start(self):
        """Start the scheduled exams (set them to Ongoing)."""
        self.filtered(lambda r: r.state == "scheduled").write(
            {"state": "ongoing"})

    def action_start_valuation(self):
        """Move the ongoing exams to Valuation."""
        self.filtered(lambda r: r.state == "ongoing").write(
            {"state": "valuation"})

    def action_publish_results(self):
        """Publish the results of the exams and set them to Results Published.

        Only administrators may publish results, except for unit tests. Draft
        results become published; an exam with no result cannot be published.
        """
        if (
                not self.env.user.has_group(
                    "education_core.group_education_admin")
                and any(rec.exam_type != "unit_test" for rec in self)
        ):
            raise AccessError(
                _("Only administrators can publish examination results."))

        for rec in self.filtered(lambda r: r.state in ("ongoing", "valuation",
                                                       "result_published",
                                                       "closed")):
            draft_results = rec.result_ids.filtered(
                lambda r: r.state == "draft")
            if not rec.result_ids and rec.state in ("ongoing", "valuation"):
                raise UserError(
                    _("No results entered for exam '%s'.", rec.name)
                )
            now = fields.Datetime.now()
            if draft_results:
                draft_results.write(
                    {"state": "published", "published_at": now})
            if rec.state in ("ongoing", "valuation"):
                rec.write({"state": "result_published", "published_at": now})
            rec.message_post(
                body=_("Results published / republished (%d record(s)).",
                       len(draft_results or rec.result_ids))
            )

    def action_close(self):
        """Close the exams whose results are published."""
        self.filtered(
            lambda r: r.state == "result_published"
        ).write({"state": "closed"})

    def action_reset_draft(self):
        """Reset scheduled exams to Draft; other states are refused."""
        for rec in self:
            if rec.state != "scheduled":
                raise UserError(
                    _("Only examinations in 'Scheduled' state can be reset "
                      "to Draft.")
                )
            rec.write({"state": "draft"})
