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
"""Education Scholarship Application Model."""

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class EducationScholarshipApplication(models.Model):
    """Scholarship Application submitted by or on behalf of students."""

    _name = "education.scholarship.application"
    _description = "Scholarship Application"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    # --- Basic Fields ---
    name = fields.Char(
        string="Application Number",
        required=True,
        copy=False,
        readonly=True,
        default="New",
        help="Unique reference number of the scholarship application.",
    )
    application_date = fields.Date(
        string="Application Date",
        default=fields.Date.context_today,
        tracking=True,
        help="Date on which the scholarship application was created.",
    )
    family_income = fields.Float(
        string="Family Income",
        tracking=True,
        help="Annual family income of the applicant.",
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("submitted", "Submitted"),
            ("review", "Under Review"),
            ("approved", "Approved"),
            ("rejected", "Rejected"),
        ],
        string="Status",
        default="draft",
        tracking=True,
        required=True,
        help="Current processing stage of the scholarship application.",
    )
    rejection_reason = fields.Text(
        string="Rejection Reason",
        tracking=True,
        help="Explanation provided when this application is rejected.",
    )
    remarks = fields.Text(
        string="Remarks",
        help="Internal reviewer notes and comments about this application.",
    )

    # --- Relational Fields ---
    student_id = fields.Many2one(
        "education.enrollment",
        string="Student",
        required=True,
        tracking=True,
        help="Enrolled student applying for this scholarship.",
    )
    scholarship_id = fields.Many2one(
        "education.scholarship",
        string="Scholarship",
        required=True,
        tracking=True,
        help="Scholarship program being applied for.",
    )
    academic_year_id = fields.Many2one(
        "education.academic.year",
        string="Academic Year",
        related="student_id.academic_year_id",
        store=True,
        readonly=True,
        tracking=True,
        help="Academic year corresponding to the student's enrollment.",
    )
    invoice_id = fields.Many2one(
        comodel_name="account.move",
        string="Bill",
        readonly=True,
        help="Vendor bill or disbursement entry generated upon approval.",
    )
    submitted_criteria_ids = fields.One2many(
        "education.scholarship.application.criteria",
        "application_id",
        string="Submitted Criteria",
        help="Evaluation criteria submitted by the applicant.",
    )
    document_ids = fields.Many2many(
        "ir.attachment",
        string="Supporting Documents",
        help="Supporting documents and certificates attached to application.",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="scholarship_id.company_id",
        help="Educational institution or company owning this record.",
    )

    # --- Constrains Methods ---
    @api.constrains("student_id", "scholarship_id")
    def _check_unique_application(self):
        """A student cannot apply for the same scholarship twice."""
        for rec in self:
            domain = [
                ("student_id", "=", rec.student_id.id),
                ("scholarship_id", "=", rec.scholarship_id.id),
                ("id", "!=", rec.id),
            ]
            if self.search_count(domain) > 0:
                raise ValidationError(
                    _("A student cannot apply for the same scholarship "
                      "twice!")
                )

    # --- CRUD Overrides ---
    @api.model_create_multi
    def create(self, vals_list):
        """Create applications and number them with the company sequence."""
        sequence = self.env["ir.sequence"].sudo().search(
            [("code", "=", "education.scholarship.application"),
             ("company_id", "=", self.env.company.id)])
        if not sequence:
            sequence.sudo().create({
                "code": "education.scholarship.application",
                "name": "Scholarship Application Sequence",
                "prefix": "SA/%(year)s/",
                "padding": 5,
                "number_increment": 1,
                "number_next": 1,
                "company_id": self.env.company.id,
            })
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = (
                        self.env["ir.sequence"].next_by_code(
                            "education.scholarship.application"
                        )
                        or "New"
                )
        return super().create(vals_list)

    # --- Action Methods ---
    def action_submit(self):
        """Submit the application."""
        self.write({"state": "submitted"})

    def action_review(self):
        """Put the application under review."""
        self.write({"state": "review"})

    def action_approve(self):
        """Approve the application and raise the scholarship bill.

        The student's enrollment needs a partner to receive the disbursal,
        otherwise a ``UserError`` is raised.
        """
        self.ensure_one()
        if not self.student_id.student_partner_id:
            raise UserError(
                _("The student enrollment does not have an associated "
                  "partner for disbursal.")
            )

        self.write({"state": "approved"})
        product = self.env.ref("education_scholarship.scholarship_product")

        bill = self.env["account.move"].create({
            "move_type": "in_invoice",
            "invoice_date": fields.Date.context_today(self),
            "partner_id": self.student_id.student_partner_id.id,
            "invoice_type": "scholarship",
            "invoice_line_ids": [
                fields.Command.create({
                    "product_id": product.id,
                    "name": _("Scholarship: %s") % self.scholarship_id.name,
                    "quantity": 1,
                    "price_unit": self.scholarship_id.amount,
                })
            ],
        })
        self.invoice_id = bill.id

        if self.scholarship_id.available_scholarships > 0:
            approved_count = self.search_count([
                ("scholarship_id", "=", self.scholarship_id.id),
                ("state", "=", "approved"),
            ])
            if (
                    approved_count >=
                    self.scholarship_id.available_scholarships
                    and self.scholarship_id.state == "active"
            ):
                self.scholarship_id.action_close_scholarship()

    def action_reject(self):
        """Open the rejection wizard popup."""
        self.ensure_one()
        return {
            "name": _("Reject Scholarship Application"),
            "type": "ir.actions.act_window",
            "res_model": "scholarship.application.reject",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_application_id": self.id,
            },
        }

    def action_view_invoice(self):
        """Open the form view of the generated bill/invoice."""
        self.ensure_one()
        return {
            "name": _("Bill"),
            "type": "ir.actions.act_window",
            "res_model": "account.move",
            "view_mode": "form",
            "res_id": self.invoice_id.id,
            "target": "current",
        }
