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
    )
    code = fields.Char(
        string="Exam Code",
        readonly=True,
        copy=False,
        default="New",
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
    )
    date_to = fields.Date(
        string="End Date",
        required=True,
    )
    published_at = fields.Datetime(
        string="Results Published Date",
        readonly=True,
        copy=False,
        tracking=True,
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
    )
    notes = fields.Text(string="Instructions / Notes")

    # ── 2. Relational Fields ──────────────────────────────────────────────
    academic_year_id = fields.Many2one(
        comodel_name="education.academic.year",
        string="Academic Year",
        default=lambda self: self.env[
            'education.academic.year'].get_current_year(),
        required=True,
        index=True,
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
    )
    seating_ids = fields.One2many(
        comodel_name="education.exam.seating",
        inverse_name="exam_id",
        string="Seating Plan",
    )
    invigilator_ids = fields.One2many(
        comodel_name="education.exam.invigilator",
        inverse_name="exam_id",
        string="Invigilators",
    )
    result_ids = fields.One2many(
        comodel_name="education.exam.result",
        inverse_name="exam_id",
        string="Results",
        copy=False,
    )
    invoice_ids = fields.One2many(
        comodel_name="account.move",
        inverse_name="exam_id",
        string="Invoices",
        copy=False,
    )
    class_ids = fields.Many2many(
        comodel_name="education.class",
        relation="education_exam_class_rel",
        column1="exam_id",
        column2="class_id",
        string="Classes",
    )
    registered_enrollment_ids = fields.Many2many(
        comodel_name="education.enrollment",
        relation="education_exam_enrollment_rel",
        column1="exam_id",
        column2="enrollment_id",
        string="Registered Students",
        copy=False,
    )

    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="academic_year_id.company_id"
    )

    # ── 3. Computed Fields ────────────────────────────────────────────────
    subject_count = fields.Integer(
        string="Subjects",
        compute="_compute_counts",
    )
    seating_count = fields.Integer(
        string="Seats Assigned",
        compute="_compute_counts",
    )
    result_count = fields.Integer(
        string="Results",
        compute="_compute_counts",
    )
    invoice_count = fields.Integer(
        string="Invoices",
        compute="_compute_invoice_count",
    )
    enrollment_count = fields.Integer(
        string="Enrollments",
        compute="_compute_invoice_count",
    )

    # ── 4. Company & System Fields ────────────────────────────────────────

    _code_unique = models.Constraint(
        "UNIQUE(code, company_id)",
        "Exam Code must be unique.",
    )

    # ── 5. CRUD Overrides ─────────────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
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
        default = dict(default or {})
        vals_list = super().copy_data(default=default)
        for rec, vals in zip(self, vals_list):
            if "name" not in default:
                vals["name"] = _("Copy of %s", rec.name or "")
        return vals_list

    # ── 6. Compute Methods ────────────────────────────────────────────────
    @api.depends("subject_line_ids", "seating_ids", "result_ids")
    def _compute_counts(self):
        for rec in self:
            rec.subject_count = len(rec.subject_line_ids)
            rec.seating_count = len(rec.seating_ids)
            rec.result_count = len(rec.result_ids)

    @api.depends("invoice_ids", "registered_enrollment_ids")
    def _compute_invoice_count(self):
        for rec in self:
            rec.invoice_count = len(rec.invoice_ids)
            rec.enrollment_count = len(rec.registered_enrollment_ids)

    # ── 7. Constrains Methods ─────────────────────────────────────────────
    @api.constrains("date_from", "date_to")
    def _check_dates(self):
        for rec in self:
            if rec.date_from and rec.date_to and rec.date_to < rec.date_from:
                raise ValidationError(
                    _("End Date must be on or after Start Date.")
                )

    # ── 8. Onchange Methods ───────────────────────────────────────────────
    @api.onchange("is_paid_exam")
    def _onchange_is_paid_exam(self):
        self.hall_ticket = self.is_paid_exam

    # ── 9. Action Methods (Smart Buttons & Wizards) ───────────────────────
    def action_view_invoices(self):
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
        self.ensure_one()
        if (not self.subject_line_ids or self.state not in
                ("draft", "closed_registration")):
            raise UserError(
                _("Add at least one subject before scheduling exam '%s'.",
                  self.name)
            )
        self.write({"state": "scheduled"})

    def action_start(self):
        self.filtered(lambda r: r.state == "scheduled").write(
            {"state": "ongoing"})

    def action_start_valuation(self):
        self.filtered(lambda r: r.state == "ongoing").write(
            {"state": "valuation"})

    def action_publish_results(self):
        if (
                not self.env.user.has_group(
                    "education_security.group_education_admin")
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
        self.filtered(
            lambda r: r.state == "result_published"
        ).write({"state": "closed"})

    def action_reset_draft(self):
        for rec in self:
            if rec.state != "scheduled":
                raise UserError(
                    _("Only examinations in 'Scheduled' state can be reset "
                      "to Draft.")
                )
            rec.write({"state": "draft"})
