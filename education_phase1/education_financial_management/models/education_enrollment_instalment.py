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
"""Specific scheduled installments for student enrollments.

Tracks installment schedules, calculates net amounts after scholarship,
monitors invoice payment status, and generates customer invoices.
"""
import logging

from odoo import api, fields, models, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class EducationEnrollmentInstallment(models.Model):
    """Specific scheduled installment for an enrollment."""

    # Model Attributes
    _name = "education.enrollment.installment"
    _description = "Student Fee Installment"
    _order = "sequence, due_date, id"

    # Basic Fields
    sequence = fields.Integer(
        default=10,
        help="Display and sorting order of the installment.",
    )
    name = fields.Char(
        string="Installment / Period",
        required=True,
        help="Name or period label of the fee installment.",
    )
    due_date = fields.Date(
        string="Due Date",
        help="Deadline date for paying this fee installment.",
    )
    percentage = fields.Float(
        string="Percentage (%)",
        default=0.0,
        help="Share percentage of total fee allocated to this installment.",
    )

    # Relational Fields
    enrollment_id = fields.Many2one(
        "education.enrollment",
        string="Enrollment",
        required=True,
        ondelete="cascade",
        index=True,
        help="Student enrollment associated with this installment.",
    )
    plan_installment_id = fields.Many2one(
        "education.fee.plan.installment",
        string="Fee Plan Installment Template",
        ondelete="set null",
        help="Template fee plan installment this was generated from.",
    )
    invoice_id = fields.Many2one(
        "account.move",
        string="Invoice",
        ondelete="set null",
        domain=[("move_type", "=", "out_invoice")],
        help="Customer fee invoice generated for this installment.",
    )

    # Computed & Related Fields
    currency_id = fields.Many2one(
        related="enrollment_id.fee_plan_id.currency_id",
        string="Currency",
        readonly=True,
        help="Currency used for this fee installment.",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="enrollment_id.company_id",
        help="Educational institution or company owning this record.",
    )
    amount = fields.Float(
        string="Amount",
        compute="_compute_amount",
        store=True,
        help="Net installment fee amount after scholarship deduction.",
    )
    fee_state = fields.Selection(
        selection=[
            ("draft", "Pending"),
            ("invoiced", "Invoiced"),
            ("partial", "Partially Paid"),
            ("paid", "Paid"),
            ("overdue", "Overdue"),
        ],
        string="Status",
        compute="_compute_fee_state",
        store=True,
        default="draft",
        help="Current payment and invoicing status of the installment.",
    )

    # Compute Methods
    @api.depends(
        "enrollment_id.fee_plan_id.total_amount",
        "enrollment_id.scholarship_amount",
        "percentage",
    )
    def _compute_amount(self):
        """Instalment amount: its share of the fee plan total less the
        scholarship.
        """
        for rec in self:
            if rec.enrollment_id and rec.enrollment_id.fee_plan_id:
                base_fee = rec.enrollment_id.fee_plan_id.total_amount
                scholarship = rec.enrollment_id.scholarship_amount or 0.0
                net_total = max(0.0, base_fee - scholarship)
                rec.amount = round((net_total * rec.percentage) / 100.0, 2)
            else:
                rec.amount = 0.0

    @api.depends(
        "invoice_id",
        "invoice_id.state",
        "invoice_id.payment_state",
        "invoice_id.amount_residual",
        "due_date",
    )
    def _compute_fee_state(self):
        """Compute the status of each instalment from its invoice and due
        date.
        """
        today = fields.Date.today()
        for rec in self:
            inv = rec.invoice_id
            if not inv or inv.state == "cancel":
                if rec.due_date and rec.due_date < today:
                    rec.fee_state = "overdue"
                else:
                    rec.fee_state = "draft"
            elif inv.payment_state in ("paid", "in_payment"):
                rec.fee_state = "paid"
            elif inv.amount_residual < inv.amount_total:
                rec.fee_state = "partial"
            elif (inv.invoice_date_due and inv.invoice_date_due < today) or (
                    rec.due_date and rec.due_date < today
            ):
                rec.fee_state = "overdue"
            else:
                rec.fee_state = "invoiced"

    # Action Methods
    def action_generate_invoice(self):
        """Generate customer invoice (account.move) for this specific
        installment."""
        self.ensure_one()
        enrollment = self.enrollment_id
        if not enrollment.fee_plan_id:
            raise UserError(_("Assign a Fee Plan to the enrollment first."))
        if not enrollment.student_partner_id:
            raise UserError(
                _("Student does not have a portal account. "
                  "Approve the application first.")
            )
        if self.invoice_id and self.invoice_id.state != "cancel":
            raise UserError(
                _("An invoice already exists for installment '%s'. "
                  "Cancel it first to re-generate.") % self.name
            )

        invoice = self.env["account.move"].create({
            "move_type": "out_invoice",
            "partner_id": enrollment.student_partner_id.id,
            "enrollment_id": enrollment.id,
            "installment_id": self.id,
            "invoice_date": fields.Date.today(),
            "invoice_type": "general",
            "invoice_date_due": self.due_date or fields.Date.today(),
            "narration": _("Fee invoice for %s — %s (%s)") % (
                enrollment.student_name,
                enrollment.fee_plan_id.name,
                self.name,
            ),
        })
        pct = self.percentage / 100.0 if self.percentage > 0 else 1.0
        move_lines = []
        for line in enrollment.fee_plan_id.line_ids:
            line_amount = round(line.amount * pct, 2)
            if line.fee_type_id.application_type != "common":
                fee_application_type = line.fee_type_id.application_type
                try:
                    if (fee_application_type == "hostel" and
                            "edu.hotel.allocation" in self.env):
                        allocation = self.env["edu.hotel.allocation"].search([
                            ("enrollment_id", "=", enrollment.id),
                            ("state", "in", ["confirmed"]),
                        ], limit=1)
                        if allocation:
                            line_amount = allocation.hostel_fee
                            allocation.previous_invoice_date = (
                                invoice.invoice_date)
                            allocation.invoice_ids = [
                                fields.Command.link(invoice.id)]

                    if fee_application_type == "transport":
                        model_name = (
                            "education.transport.assignment"
                            if "education.transport.assignment" in self.env
                            else None
                        )
                        if model_name:
                            transport = self.env[model_name].search([
                                ("state", "=", "active"),
                                ("enrollment_id", "in", [enrollment.id]),
                                "|",
                                ("next_invoice_date", "!=", False),
                                ("next_invoice_date", "<=",
                                 fields.Date.today()),
                            ], limit=1)
                            if transport:
                                line_amount = transport.transport_fee
                                transport.invoice_ids = [
                                    fields.Command.link(invoice.id)]
                                transport.next_invoice_date = (
                                    transport._get_due_date())

                    if (fee_application_type == "exam" and "education.exam"
                            in self.env):
                        exam = self.env["education.exam"].search([
                            ("class_ids", "in", [enrollment.class_id.id]),
                            ("state", "in", ["scheduled"]),
                            ("is_paid_exam", "=", True),
                            ("registered_enrollment_ids", "not in",
                             [enrollment.id]),
                        ], limit=1)
                        if exam:
                            exam.registered_enrollment_ids = [
                                fields.Command.link(enrollment.id)]
                            exam.invoice_ids = [
                                fields.Command.link(invoice.id)]
                            line_amount = exam.exam_fee
                except Exception as e:
                    _logger.warning(
                        "Error resolving dynamic fee line for installment "
                        "'%s': %s",
                        self.name,
                        e,
                    )

            if line_amount > 0:
                move_lines.append((0, 0, {
                    "name": f"{line.fee_type_id.name} — {self.name}",
                    "quantity": 1,
                    "product_id": line.fee_type_id.product_id.id,
                    "price_unit": line_amount,
                    "account_id": (
                            line.account_id.id
                            or enrollment._get_default_income_account().id
                    ),
                    "tax_ids": [(6, 0, line.tax_ids.ids)],
                }))
            invoice.fee_component_ids = [
                fields.Command.link(line.fee_type_id.id)]

        # Scholarship deduction proportional to installment percentage
        if enrollment.scholarship_amount > 0:
            scholarship_part = round(enrollment.scholarship_amount * pct, 2)
            if scholarship_part > 0:
                move_lines.append((0, 0, {
                    "name": _("Scholarship Deduction — %s") % self.name,
                    "quantity": 1,
                    "price_unit": -scholarship_part,
                    "account_id": enrollment._get_default_income_account().id,
                }))
        invoice.update({
            "invoice_line_ids": move_lines,
        })
        self.invoice_id = invoice.id
        enrollment.message_post(
            body=_(
                "Fee invoice %s generated for installment '%s' "
                "(total: %.2f).")
                 % (invoice.name, self.name, invoice.amount_total)
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Fee Invoice"),
            "res_model": "account.move",
            "res_id": invoice.id,
            "view_mode": "form",
            "target": "current",
        }
