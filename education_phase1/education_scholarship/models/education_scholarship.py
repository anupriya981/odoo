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
"""Education Scholarship Model."""

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class EducationScholarship(models.Model):
    """Scholarship Program definition and lifecycle management."""

    _name = "education.scholarship"
    _description = "Scholarship Program"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    # --- Basic Fields ---
    name = fields.Char(
        string="Scholarship Name",
        required=True,
        tracking=True,
        help="Full title or name of the scholarship program.",
    )
    scholarship_type = fields.Selection(
        selection=[
            ("merit", "Merit-based"),
            ("need", "Need-based"),
            ("sports", "Sports/Athletics"),
            ("other", "Other"),
        ],
        string="Scholarship Type",
        required=True,
        tracking=True,
        help="Classification of scholarship (e.g. Merit, Need, Sports).",
    )
    amount = fields.Float(
        string="Scholarship Amount",
        tracking=True,
        help="Monetary grant or fee waiver amount awarded per student.",
    )
    available_scholarships = fields.Integer(
        string="Number of Available Scholarships",
        tracking=True,
        help="Maximum number of students who can receive this scholarship.",
    )
    start_date = fields.Date(
        string="Application Start Date",
        tracking=True,
        help="Opening date for accepting scholarship applications.",
    )
    end_date = fields.Date(
        string="Application End Date",
        tracking=True,
        help="Deadline date for submitting scholarship applications.",
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("active", "Active"),
            ("closed", "Closed"),
        ],
        string="Status",
        default="draft",
        tracking=True,
        required=True,
        help="Current workflow lifecycle stage of the scholarship.",
    )
    description = fields.Text(
        string="Description",
        help="Detailed overview and guidelines of the scholarship program.",
    )

    # --- Relational Fields ---
    academic_year_id = fields.Many2one(
        comodel_name="education.academic.year",
        string="Academic Year",
        required=True,
        tracking=True,
        help="Academic year during which this scholarship is offered.",
    )
    eligibility_ids = fields.Many2many(
        comodel_name="education.scholarship.eligibility.criteria",
        relation="scholarship_criteria_rel",
        column1="scholarship_id",
        column2="criteria_id",
        string="Eligibility Criteria",
        help="Rules and criteria required to qualify for this scholarship.",
    )

    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="academic_year_id.company_id",
        help="Educational institution or company offering this scholarship.",
    )
    # --- Computed Fields ---
    application_count = fields.Integer(
        string="Application Count",
        compute="_compute_application_count",
        help="Total number of applications received for this scholarship.",
    )

    # --- Compute Methods ---
    def _compute_application_count(self):
        """Count the applications made for each scholarship."""
        for rec in self:
            rec.application_count = self.env[
                "education.scholarship.application"
            ].search_count([("scholarship_id", "=", rec.id)])

    # --- Constrains Methods ---
    @api.constrains("name")
    def _check_unique_name(self):
        """Scholarship names must be unique, ignoring case."""
        for rec in self:
            if rec.name:
                domain = [
                    ("name", "=ilike", rec.name.strip()),
                    ("id", "!=", rec.id),
                ]
                if self.search_count(domain) > 0:
                    raise ValidationError(
                        _("A scholarship with this name already exists!")
                    )

    @api.constrains("start_date")
    def _check_start_date(self):
        """Prevent saving a start_date in the past for draft scholarships."""
        today = fields.Date.today()
        for rec in self:
            if (rec.start_date and rec.start_date < today and rec.state ==
                    "draft"):
                raise ValidationError(
                    _(
                        "The Application Start Date cannot be set to a past "
                        "date. "
                        "Please select today or a future date."
                    )
                )

    @api.constrains("start_date", "end_date")
    def _check_dates(self):
        """The application end date cannot be before the start date."""
        for rec in self:
            if (rec.start_date and rec.end_date and rec.end_date <
                    rec.start_date):
                raise ValidationError(
                    _("Application End Date cannot be earlier than Start "
                      "Date.")
                )

    # --- CRUD Overrides ---
    def copy(self, default=None):
        """Duplicating a scholarship is not allowed."""
        raise UserError(_("Duplicating a scholarship record is not allowed."))

    # --- Action Methods ---
    def action_view_applications(self):
        """Open the applications made for this scholarship."""
        self.ensure_one()
        return {
            "name": _("Scholarship Applications"),
            "type": "ir.actions.act_window",
            "res_model": "education.scholarship.application",
            "view_mode": "list,form",
            "domain": [("scholarship_id", "=", self.id)],
            "context": {"default_scholarship_id": self.id},
        }

    def action_open_scholarship(self):
        """Open Scholarship button handler.
        - Sets state to 'active'.
        - If start_date is not set or in future, updates to today.
        """
        for rec in self:
            if rec.state == "closed":
                raise UserError(
                    _("A closed scholarship cannot be re-opened."))
            today = fields.Date.today()
            if not rec.start_date or rec.start_date > today:
                rec.start_date = today
            rec.state = "active"
            rec.message_post(body=_("Scholarship opened and set to Active."))

    def action_close_scholarship(self):
        """Close Scholarship button handler.
        Transitions state from active to closed.
        """
        for rec in self:
            if rec.state != "active":
                raise UserError(_("Only active scholarships can be closed."))
            rec.state = "closed"
            rec.message_post(body=_("Scholarship closed."))

    # --- Cron / Scheduled Methods ---
    @api.model
    def _cron_update_scholarship_state(self):
        """Scheduled action: activate scholarships whose start_date is today,
        and close scholarships whose end_date has passed."""
        today = fields.Date.today()
        to_activate = self.search([
            ("state", "=", "draft"),
            ("start_date", "<=", today),
            ("start_date", "!=", False),
        ])
        to_activate.write({"state": "active"})
        for rec in to_activate:
            rec.message_post(
                body=_("Scholarship automatically activated on start date.")
            )

        to_close = self.search([
            ("state", "=", "active"),
            ("end_date", "<", today),
            ("end_date", "!=", False),
        ])
        to_close.write({"state": "closed"})
        for rec in to_close:
            rec.message_post(
                body=_(
                    "Scholarship automatically closed after application end "
                    "date."
                )
            )
