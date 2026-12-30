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
"""Fee Plan Management for Education ERP.

Defines fee structures, configurable installment schedules,
and chargeable fee components.
"""
from typing import Self

from dateutil.relativedelta import relativedelta

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from odoo.orm.types import ValuesType


class EducationFeePlan(models.Model):
    """Fee structure: collection of chargeable components for a
    programme/year."""

    # Model Attributes
    _name = "education.fee.plan"
    _description = "Fee Plan"
    _inherit = ["mail.thread"]
    _order = "academic_year_id desc, name"
    _rec_name = "name"

    # Basic Fields
    name = fields.Char(
        string="Plan Name",
        required=True,
        tracking=True,
        help="Name or title of the fee plan (e.g. B.Tech 2026-27 Fee Plan).",
    )
    active = fields.Boolean(
        default=True,
        help="Set to false to archive this fee plan.",
    )
    schedule_type = fields.Selection(
        selection=[
            ("one_time", "One-time / Annual"),
            ("monthly", "Monthly"),
            ("quarterly", "Quarterly / Term"),
            ("semester", "Semester-wise (Bi-annual)"),
            ("custom", "Custom Installments"),
        ],
        string="Schedule Type",
        required=True,
        default="one_time",
        tracking=True,
        help="Configurable payment schedule for invoice generation.",
    )
    auto_generate_invoices = fields.Boolean(
        string="Auto-generate Invoices via Cron",
        default=True,
        help="If enabled, daily cron will automatically generate invoices "
             "for scheduled installments when their due date arrives.",
    )
    notes = fields.Text(
        string="Notes",
        help="Additional terms, instructions, or notes about this fee plan.",
    )

    # Relational Fields
    academic_year_id = fields.Many2one(
        "education.academic.year",
        string="Academic Year",
        required=True,
        index=True,
        default=lambda self: self.env[
            "education.academic.year"].get_current_year(),
        help="Academic year for which this fee plan is defined.",
    )
    program_id = fields.Many2one(
        "education.program",
        string="Programme",
        help="Leave blank to apply to all programmes.",
        required=True,
    )
    class_ids = fields.Many2many(
        comodel_name="education.class",
        relation="education_fee_plan_class_rel",
        column1="fee_plan_id",
        column2="class_id",
        string="Applicable Classes",
        help="Leave blank to apply to all classes in the academic year.",
        readonly=True,
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="academic_year_id.company_id",
        help="Educational institution or company owning this fee plan.",
    )
    currency_id = fields.Many2one(
        "res.currency",
        related="company_id.currency_id",
        depends=["company_id"],
        string="Currency",
        readonly=True,
        help="Currency used for all fee components in this plan.",
    )
    line_ids = fields.One2many(
        "education.fee.line",
        "fee_plan_id",
        string="Fee Components",
        help="Chargeable fee components belonging to this fee plan.",
    )
    installment_ids = fields.One2many(
        "education.fee.plan.installment",
        "fee_plan_id",
        string="Installment Schedule",
        copy=True,
        help="Scheduled installment breakdown templates for this plan.",
    )

    # Computed Fields
    total_amount = fields.Float(
        string="Total Amount",
        compute="_compute_total",
        store=True,
        help="Total sum of all fee components in this plan.",
    )
    total_installment_percentage = fields.Float(
        string="Total Percentage",
        compute="_compute_installment_totals",
        store=True,
        help="Sum of percentages across all scheduled installments.",
    )

    # Compute Methods
    @api.depends("line_ids.amount")
    def _compute_total(self):
        """Total of the fee plan: the sum of its fee lines."""
        for rec in self:
            rec.total_amount = sum(rec.line_ids.mapped("amount"))

    @api.depends("installment_ids.percentage")
    def _compute_installment_totals(self):
        """Sum of the instalment percentages of each plan."""
        for rec in self:
            rec.total_installment_percentage = sum(
                rec.installment_ids.mapped("percentage"))

    # Constrains Methods
    @api.constrains("line_ids")
    def _check_lines(self):
        """Fee lines of a common component need a positive amount."""
        for rec in self:
            for line in rec.line_ids:
                if (line.amount <= 0 and line.fee_type_id.application_type ==
                        "common"):
                    raise ValidationError(
                        _("Amount must be greater than zero for component "
                          "'%s'.")
                        % line.component
                    )

    @api.constrains("schedule_type", "installment_ids")
    def _check_installment_percentages(self):
        """Instalment percentages must add up to 100 (not for one-time plans).
        """
        for rec in self:
            if rec.installment_ids and rec.schedule_type != "one_time":
                total_pct = sum(rec.installment_ids.mapped("percentage"))
                if abs(total_pct - 100.0) > 0.05:
                    raise ValidationError(
                        _("Total installment percentage must equal 100%% for "
                          "plan '%s'. Current total is %.2f%%.")
                        % (rec.name, total_pct)
                    )

    @api.onchange("program_id")
    def _onchange_program_id(self):
        """Select all the classes of the program as the plan's classes."""
        self.ensure_one()
        if self.program_id:
            self.class_ids = self.program_id.class_ids.ids
        else:
            self.class_ids = []

    # CRUD Overrides
    @api.model_create_multi
    def create(self, vals_list: list[ValuesType]) -> Self:
        """Create fee plans and assign them to the enrollments of their
        classes.
        """
        plans = super().create(vals_list)
        plans._assign_plan_to_enrollments()
        return plans

    def write(self, vals: ValuesType) -> bool:
        """Reassign the plan to enrollments when its classes, year or program
        change.
        """
        result = super().write(vals)
        if any(field in vals for field in
               ("class_ids", "academic_year_id", "program_id")):
            self._assign_plan_to_enrollments()
        return result

    # Action Methods
    def action_generate_installments(self):
        """Generate default installment template lines based on
        schedule_type and academic year dates."""
        self.ensure_one()
        start_date = self.academic_year_id.date_start or fields.Date.today()
        end_date = self.academic_year_id.date_end

        lines = []
        if self.schedule_type == "one_time":
            first_due = self.line_ids.sorted("due_date")[
                            :1].due_date or start_date
            lines.append((0, 0, {
                "sequence": 10,
                "name": _("Annual / Full Fee"),
                "percentage": 100.0,
                "due_date": first_due,
            }))
        elif self.schedule_type == "semester":
            sem2_date = start_date + relativedelta(months=6)
            if end_date and sem2_date > end_date:
                sem2_date = start_date + (end_date - start_date) / 2
            lines.append((0, 0, {
                "sequence": 10,
                "name": _("Semester 1 Fee"),
                "percentage": 50.0,
                "due_date": start_date,
            }))
            lines.append((0, 0, {
                "sequence": 20,
                "name": _("Semester 2 Fee"),
                "percentage": 50.0,
                "due_date": sem2_date,
            }))
        elif self.schedule_type == "quarterly":
            for i in range(4):
                due = start_date + relativedelta(months=3 * i)
                if end_date and due > end_date:
                    due = end_date
                lines.append((0, 0, {
                    "sequence": (i + 1) * 10,
                    "name": _("Term %d Fee") % (i + 1),
                    "percentage": 25.0,
                    "due_date": due,
                }))
        elif self.schedule_type == "monthly":
            months_count = 12
            if end_date:
                diff_months = (end_date.year - start_date.year) * 12 + (
                            end_date.month - start_date.month) + 1
                if 1 <= diff_months <= 24:
                    months_count = diff_months
            pct_per_month = round(100.0 / months_count, 2)
            remaining_pct = 100.0
            for i in range(months_count):
                due = start_date + relativedelta(months=i)
                pct = pct_per_month if i < months_count - 1 else round(
                    remaining_pct, 2)
                remaining_pct -= pct
                month_name = due.strftime("%B %Y")
                lines.append((0, 0, {
                    "sequence": (i + 1) * 10,
                    "name": _("Month %d (%s)") % (i + 1, month_name),
                    "percentage": pct,
                    "due_date": due,
                }))
        elif self.schedule_type == "custom":
            if not self.installment_ids:
                lines.append((0, 0, {
                    "sequence": 10,
                    "name": _("Installment 1"),
                    "percentage": 100.0,
                    "due_date": start_date,
                }))

        if lines:
            self.installment_ids = [(5, 0, 0)] + lines

    # Business Methods
    def _assign_plan_to_enrollments(self):
        """Assign this fee plan to enrollments belonging to its classes."""
        enrollment_obj = self.env["education.enrollment"]
        for plan in self:
            if not plan.class_ids:
                continue
            domain = [("class_id", "in", plan.class_ids.ids)]
            if plan.academic_year_id:
                domain.append(
                    ("academic_year_id", "=", plan.academic_year_id.id))
            if plan.program_id:
                domain.append(("program_id", "=", plan.program_id.id))
            enrollments = enrollment_obj.search(domain)
            enrollments.write({"fee_plan_id": plan.id})


class EducationFeePlanInstallment(models.Model):
    """Installment schedule template line within a fee plan."""

    # Model Attributes
    _name = "education.fee.plan.installment"
    _description = "Fee Plan Installment Template"
    _order = "sequence, due_date, id"

    # Basic Fields
    sequence = fields.Integer(
        default=10,
        help="Display and sorting order of the installment.",
    )
    name = fields.Char(
        string="Installment / Period",
        required=True,
        help="Period label or title of the installment.",
    )
    due_date = fields.Date(
        string="Due Date",
        help="Default deadline date for this installment.",
    )
    percentage = fields.Float(
        string="Percentage (%)",
        required=True,
        default=0.0,
        help="Percentage of the total fee plan allocated to this "
             "installment.",
    )

    # Relational Fields
    fee_plan_id = fields.Many2one(
        "education.fee.plan",
        string="Fee Plan",
        required=True,
        ondelete="cascade",
        index=True,
        help="Parent fee plan template for this installment.",
    )

    # Computed & Related Fields
    currency_id = fields.Many2one(
        related="fee_plan_id.currency_id",
        string="Currency",
        help="Currency used for this fee installment.",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="fee_plan_id.company_id",
        help="Educational institution or company owning this record.",
    )
    amount = fields.Float(
        string="Estimated Amount",
        compute="_compute_amount",
        help="Estimated fee amount based on plan total.",
    )

    # Compute Methods
    @api.depends("fee_plan_id.total_amount", "percentage")
    def _compute_amount(self):
        """Instalment amount: its percentage of the fee plan total."""
        for rec in self:
            rec.amount = round(
                (rec.fee_plan_id.total_amount * rec.percentage) / 100.0, 2)


class EducationFeeLine(models.Model):
    """One chargeable component within a fee plan."""

    # Model Attributes
    _name = "education.fee.line"
    _description = "Fee Component"
    _order = "due_date, sequence"

    # Basic Fields
    sequence = fields.Integer(
        default=10,
        help="Display and sorting order of the fee component line.",
    )
    component = fields.Char(
        string="Component",
        required=True,
        help="Name or description of the fee component line.",
    )
    amount = fields.Float(
        string="Amount",
        required=True,
        default=0.0,
        help="Monetary charge amount for this fee component.",
    )
    due_date = fields.Date(
        string="Due Date",
        help="Due date for this individual fee component.",
    )

    # Relational Fields
    fee_plan_id = fields.Many2one(
        "education.fee.plan",
        string="Fee Plan",
        required=True,
        ondelete="cascade",
        index=True,
        help="Parent fee plan to which this component belongs.",
    )
    fee_type_id = fields.Many2one(
        "education.fee.component.type",
        string="Component Type",
        required=True,
        help="Category or type of the fee component.",
    )
    account_id = fields.Many2one(
        "account.account",
        string="Revenue Account",
        help="Income account for this fee component. "
             "If blank, the default income account will be used.",
        domain="[('account_type', 'like', 'income')]",
    )
    tax_ids = fields.Many2many(
        "account.tax",
        string="Taxes",
        domain="[('type_tax_use', '=', 'sale')]",
        help="Sales taxes applicable to this fee component.",
    )

    @api.constrains("amount", "fee_type_id")
    def _check_amount(self):
        """Ensure that common fee components have an amount greater than
        zero."""
        for line in self:
            if (line.fee_type_id.application_type == "common" and line.amount
                    <= 0.0):
                raise ValidationError(
                    _("Amount must be greater than zero for component '%s'.")
                    % (line.component or line.fee_type_id.name)
                )

    # Onchange Methods
    @api.onchange("fee_type_id", "amount")
    def _onchange_fee_type_id(self):
        """Default the component name; non-common types start at zero."""
        if self.fee_type_id:
            if not self.component:
                self.component = self.fee_type_id.name
            if self.fee_type_id.application_type != "common":
                self.amount = 0.0
