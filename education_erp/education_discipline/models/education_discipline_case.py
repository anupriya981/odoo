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
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError


class EducationDisciplineCase(models.Model):
    """Discipline case tracking for recording, reviewing, and resolving
    student incidents."""

    _name = "education.discipline.case"
    _description = "Discipline Case"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date desc, id desc"

    # --- 1. Basic / Text Fields ---
    name = fields.Char(
        string="Reference",
        required=True,
        copy=False,
        readonly=True,
        default="New",
    )
    description = fields.Text(string="Description/Reason")
    remarks = fields.Text(string="Remarks")

    # --- 2. Date Fields ---
    date = fields.Date(
        string="Date",
        required=True,
        default=fields.Date.context_today,
        tracking=True,
    )
    action_date = fields.Date(string="Action Date", tracking=True)

    # --- 3. Selection Fields ---
    severity = fields.Selection(
        [
            ("minor", "Minor"),
            ("moderate", "Moderate"),
            ("major", "Major"),
            ("critical", "Critical"),
        ],
        string="Severity",
        required=True,
        tracking=True,
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("reported", "Reported"),
            ("under_review", "Under Review"),
            ("action_taken", "Action Taken"),
            ("resolved", "Resolved"),
        ],
        string="Status",
        default="draft",
        required=True,
        tracking=True,
        group_expand=True,
    )

    # --- 4. Relational Fields ---
    enrollment_id = fields.Many2one(
        "education.enrollment",
        string="Reported Against",
        required=True,
        tracking=True,
    )
    violation_type_id = fields.Many2one(
        "education.violation.type",
        string="Violation Type",
        required=True,
        tracking=True,
    )
    reported_by_id = fields.Many2one(
        "res.users",
        string="Reported By",
        default=lambda self: self.env.user,
        tracking=True,
    )
    action_id = fields.Many2one(
        "education.disciplinary.action",
        string="Disciplinary Action",
        tracking=True,
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="enrollment_id.company_id",
    )

    _name_uniq = models.Constraint(
        "UNIQUE(name, company_id)",
        "Case reference must be unique.",
    )

    # --- 5. CRUD Methods ---
    @api.model_create_multi
    def create(self, vals_list):
        sequence = self.env["ir.sequence"].sudo().search(
            [("code", "=", "education.discipline.case"),
             ("company_id", "=", self.env.company.id)])
        if not sequence:
            sequence.sudo().create({
                "code": "education.discipline.case",
                "name": "Discipline Case",
                "prefix": "DISC/%(year)s/",
                "padding": 5,
                "number_increment": 1,
                "number_next": 1,
                "company_id": self.env.company.id,
            })
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = sequence.next_by_code(
                    "education.discipline.case"
                ) or "New"
            if vals.get("state") and vals["state"] != "draft":
                vals["state"] = "draft"
        return super().create(vals_list)

    # --- 6. Action Methods ---
    def action_report(self):
        for record in self:
            if (record.reported_by_id != self.env.user and not
            self.env.user.has_group(
                    "education_security.group_education_admin")):
                raise AccessError(
                    _("You can only report discipline cases created by you.")
                )
            record.sudo().write({
                "state": "reported",
            })

    def action_under_review(self):
        for record in self:
            record.state = "under_review"

    def action_take_action(self):
        for record in self:
            if not record.action_id:
                raise UserError(
                    _("Please select a Disciplinary Action before taking "
                      "action.")
                )
            if not record.action_date:
                record.action_date = fields.Date.today()
            record.state = "action_taken"

    def action_resolve(self):
        for record in self:
            record.state = "resolved"

    def action_draft(self):
        for record in self:
            record.state = "draft"
