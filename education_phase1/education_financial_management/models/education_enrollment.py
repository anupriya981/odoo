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
#    It is forbidden to publish,  distribute,  sublicense,  or sell copies
#    of the
#    Software or modified copies of the Software.
#
#    THE SOFTWARE IS PROVIDED “AS IS”,  WITHOUT WARRANTY OF ANY KIND,
#    EXPRESS OR
#    IMPLIED,  INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, 
#    FITNESS FOR A PARTICULAR PURPOSE AND NON INFRINGEMENT. IN NO EVENT SHALL
#    THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
#    LIABILITY,  WHETHER IN AN ACTION OF CONTRACT,  TORT OR OTHERWISE, ARISING
#    FROM,  OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
#    DEALINGS IN THE SOFTWARE.
#
###############################################################################
"""Extends education.enrollment with fee management.

Includes fee plans,  installment schedules,  automated invoice generation, 
and payment tracking.
"""
from typing import Self

from odoo import api, fields, models, _
from odoo.exceptions import UserError
from odoo.orm.types import ValuesType


class EducationEnrollment(models.Model):
    """Extend enrollment with fee plan,  installment schedule,  and invoice
    linking."""

    # Model Attributes
    _name = "education.enrollment"
    _inherit = ["education.enrollment", "mail.thread", "mail.activity.mixin"]

    # Basic Fields
    scholarship_amount = fields.Float(
        string="Fee Deduction",
        default=0.0,
        help="Amount deducted from invoice.",
    )

    # Relational Fields
    fee_plan_id = fields.Many2one(
        "education.fee.plan",
        string="Fee Plan",
        index=True,
        tracking=True,
        help="Assigned academic fee plan for this enrollment.",
    )
    installment_ids = fields.One2many(
        "education.enrollment.installment",
        "enrollment_id",
        string="Fee Installments",
        copy=True,
        help="Installment schedule generated from the fee plan.",
    )
    invoice_ids = fields.One2many(
        "account.move",
        "enrollment_id",
        string="Fee Invoices",
        domain=[("move_type", "=", "out_invoice")],
        help="Customer fee invoices generated for this student.",
    )

    # Computed / State Fields
    fee_state = fields.Selection(
        selection=[
            ("not_invoiced", "Not Invoiced"),
            ("invoiced", "Invoiced"),
            ("partial", "Partially Paid"),
            ("paid", "Fully Paid"),
            ("overdue", "Overdue"),
        ],
        string="Fee Status",
        compute="_compute_invoice_info",
        store=True,
        default="not_invoiced",
        help="Overall fee billing and payment status of the enrollment.",
    )
    total_fee = fields.Float(
        string="Total Fee",
        compute="_compute_invoice_info",
        store=True,
        help="Total fee amount invoiced or expected for this enrollment.",
    )
    amount_paid = fields.Float(
        string="Amount Paid",
        compute="_compute_invoice_info",
        store=True,
        help="Total fee amount paid by or on behalf of the student.",
    )
    amount_due = fields.Float(
        string="Amount Due",
        compute="_compute_invoice_info",
        store=True,
        help="Total outstanding fee amount due.",
    )
    installment_count = fields.Integer(
        string="Installment Count",
        compute="_compute_installment_count",
        help="Total number of scheduled fee installments.",
    )
    invoice_count = fields.Integer(
        string="Invoices",
        compute="_compute_invoice_count",
        help="Total number of invoices generated for this enrollment.",
    )

    # Compute Methods
    def _compute_installment_count(self):
        """Count the instalments of each enrollment."""
        for rec in self:
            rec.installment_count = len(rec.installment_ids)

    @api.depends("invoice_ids", "invoice_ids.state")
    def _compute_invoice_count(self):
        """Distinct compute method for the non-stored invoice_count field."""
        for rec in self:
            invoices = rec.invoice_ids.filtered(lambda i: i.state != "cancel")
            rec.invoice_count = len(invoices)

    @api.depends(
        "invoice_ids",
        "invoice_ids.state",
        "invoice_ids.payment_state",
        "invoice_ids.amount_total",
        "invoice_ids.amount_residual",
        "installment_ids",
        "installment_ids.fee_state",
    )
    def _compute_invoice_info(self):
        """Compute method strictly for the stored financial fields."""
        today = fields.Date.today()
        for rec in self:
            invoices = rec.invoice_ids.filtered(lambda i: i.state != "cancel")

            total = sum(invoices.mapped("amount_total"))
            residual = sum(invoices.mapped("amount_residual"))

            rec.total_fee = total
            rec.amount_paid = total - residual
            rec.amount_due = residual

            if not invoices:
                rec.fee_state = "not_invoiced"
            elif residual == 0:
                rec.fee_state = "paid"
            elif residual < total:
                rec.fee_state = "partial"
            elif any(
                    i.invoice_date_due and i.invoice_date_due < today
                    for i in invoices
                    if i.payment_state not in ("paid", "in_payment")
            ) or any(
                inst.fee_state == "overdue" for inst in rec.installment_ids):
                rec.fee_state = "overdue"
            else:
                rec.fee_state = "invoiced"

    # Onchange Methods
    @api.onchange("fee_plan_id")
    def _onchange_fee_plan_id(self):
        """Synchronise the instalments when the fee plan changes."""
        if self.fee_plan_id:
            self.action_sync_installments()

    # CRUD Overrides
    @api.model_create_multi
    def create(self, vals_list: list[ValuesType]) -> Self:
        """Create enrollments, using the fee plan of the class when none is
        given.
        """
        for vals in vals_list:
            if vals.get("class_id") and not vals.get("fee_plan_id"):
                plan = self.env["education.fee.plan"].search(
                    [("class_ids", "in", vals["class_id"])],
                    limit=1,
                )
                if plan:
                    vals["fee_plan_id"] = plan.id
        return super().create(vals_list)

    # Action Methods
    def action_sync_installments(self):
        """Synchronize installment schedule from fee plan to enrollment."""
        for rec in self:
            if not rec.fee_plan_id:
                continue
            # Keep existing installments that already have an active invoice
            existing_invoiced = rec.installment_ids.filtered(
                lambda inst: (
                    inst.invoice_id and inst.invoice_id.state != "cancel")
            )
            invoiced_template_ids = existing_invoiced.mapped(
                "plan_installment_id").ids

            new_lines = []
            if rec.fee_plan_id.installment_ids:
                for plan_inst in rec.fee_plan_id.installment_ids:
                    if plan_inst.id not in invoiced_template_ids:
                        new_lines.append((0, 0, {
                            "plan_installment_id": plan_inst.id,
                            "sequence": plan_inst.sequence,
                            "name": plan_inst.name,
                            "percentage": plan_inst.percentage,
                            "due_date": plan_inst.due_date,
                        }))
            else:
                first_due = (
                    rec.fee_plan_id.line_ids.sorted("due_date")[:1].due_date
                    if rec.fee_plan_id.line_ids
                    else fields.Date.today()
                )
                new_lines.append((0, 0, {
                    "sequence": 10,
                    "name": _("Annual / Full Fee"),
                    "percentage": 100.0,
                    "due_date": first_due,
                }))

            # Remove uninvoiced installments and add fresh lines
            uninvoiced = rec.installment_ids.filtered(
                lambda inst: (
                        not inst.invoice_id
                        or inst.invoice_id.state == "cancel"
                )
            )
            commands = [(2, inst.id) for inst in uninvoiced] + new_lines
            rec.installment_ids = commands

    def action_generate_invoice(self):
        """Generate invoice for the next pending installment (or all if
        single-installment)."""
        self.ensure_one()
        if not self.fee_plan_id:
            raise UserError(
                _("Assign a Fee Plan before generating an invoice."))
        if not self.student_partner_id:
            raise UserError(
                _("Student does not have a portal account. "
                  "Approve the application first.")
            )

        if not self.installment_ids:
            self.action_sync_installments()

        pending_installments = self.installment_ids.filtered(
            lambda
                inst: not inst.invoice_id or inst.invoice_id.state == "cancel"
        )
        if not pending_installments:
            raise UserError(
                _("All installments are already invoiced for this "
                  "enrollment. Cancel existing invoices first to "
                  "re-generate.")
            )

        target_installment = pending_installments[0]
        return target_installment.action_generate_invoice()

    def action_generate_all_invoices(self):
        """Generate invoices for all pending installments for this
        enrollment."""
        self.ensure_one()
        if not self.fee_plan_id:
            raise UserError(
                _("Assign a Fee Plan before generating an invoice."))
        if not self.student_partner_id:
            raise UserError(
                _("Student does not have a portal account. "
                  "Approve the application first.")
            )

        if not self.installment_ids:
            self.action_sync_installments()

        pending_installments = self.installment_ids.filtered(
            lambda
                inst: not inst.invoice_id or inst.invoice_id.state == "cancel"
        )
        if not pending_installments:
            raise UserError(_("No pending installments to invoice."))

        generated_invoices = self.env["account.move"]
        for inst in pending_installments:
            res = inst.action_generate_invoice()
            if res and res.get("res_id"):
                generated_invoices |= self.env["account.move"].browse(
                    res["res_id"])

        return {
            "type": "ir.actions.act_window",
            "name": _("Fee Invoices"),
            "res_model": "account.move",
            "view_mode": "list, form",
            "domain": [("id", "in", generated_invoices.ids)],
            "context": {
                "default_partner_id": self.student_partner_id.id,
                "default_move_type": "out_invoice",
            },
        }

    def action_view_invoices(self):
        """Open the fee invoices of the enrollment."""
        return {
            "type": "ir.actions.act_window",
            "name": _("Fee Invoices"),
            "res_model": "account.move",
            "view_mode": "list, form",
            "domain": [
                ("enrollment_id", "=", self.id),
                ("move_type", "=", "out_invoice"),
            ],
            "context": {
                "default_partner_id": self.student_partner_id.id,
                "default_move_type": "out_invoice",
                "default_enrollment_id": self.id,
            },
        }

    # Business Methods
    def _get_default_income_account(self):
        """Return a sensible default income account."""
        account = self.env["account.account"].search([
            ("account_type", "=", "income"),
            ("company_ids", "in", self.env.company.id),
        ], limit=1)
        if not account:
            raise UserError(
                _("No income account found. Please configure your Chart of "
                  "Accounts.")
            )
        return account
