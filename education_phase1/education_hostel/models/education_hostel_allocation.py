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
"""Hostel Room Allocation.

Manages student allocation to hostel rooms, tracking occupancy, billing,
and vacating workflows.
"""
import logging
from hmac import compare_digest
from typing import Self

from dateutil.relativedelta import relativedelta
from markupsafe import Markup

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from odoo.orm.types import ValuesType

_logger = logging.getLogger(__name__)


class EducationHostelAllocation(models.Model):
    """Allocation of a student to a hostel room."""

    _name = "education.hostel.allocation"
    _description = "Hostel Allocation"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date_from desc, id desc"
    _rec_name = "code"

    # ── 1. Basic Fields ───────────────────────────────────────────────────
    code = fields.Char(
        string="Allocation Code",
        readonly=True,
        copy=False,
        default="New",
        help="Unique reference identifier for the hostel allocation.",
    )
    date_from = fields.Date(
        string="From Date",
        required=True,
        default=fields.Date.today,
        tracking=True,
        help="Start date from which the room is allocated to the student.",
    )
    date_to = fields.Date(
        string="To Date",
        tracking=True,
        help="End date of the room allocation tenure.",
    )
    previous_invoice_date = fields.Date(
        string="Previous Invoice Date",
        help="Date on which the last hostel fee invoice was generated.",
    )
    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("vacated", "Vacated"),
        ],
        string="State",
        default="draft",
        required=True,
        tracking=True,
        help="Current stage of the student hostel allocation lifecycle.",
    )
    notes = fields.Text(
        string="Notes",
        help="Special instructions, remarks, or notes regarding allocation.",
    )

    # ── 2. Relational Fields ──────────────────────────────────────────────
    enrollment_id = fields.Many2one(
        comodel_name="education.enrollment",
        string="Enrollment",
        required=True,
        tracking=True,
        ondelete="cascade",
        help="Student enrollment record allocated to this room.",
    )
    room_id = fields.Many2one(
        comodel_name="education.hostel.room",
        string="Room",
        required=True,
        tracking=True,
        ondelete="restrict",
        help="Hostel room assigned to the student.",
    )
    current_invoice_id = fields.Many2one(
        comodel_name="account.move",
        string="Current Invoice",
        ondelete="set null",
        help="Most recently generated hostel fee invoice.",
    )
    overdue_invoice_id = fields.Many2one(
        comodel_name="account.move",
        string="Due Invoice",
        ondelete="set null",
        help="Outstanding or overdue hostel fee invoice.",
    )
    invoice_ids = fields.One2many(
        comodel_name="account.move",
        inverse_name="allocation_id",
        string="Invoices",
        help="All fee invoices generated for this allocation.",
    )

    # ── 3. Related Fields ─────────────────────────────────────────────────
    property_id = fields.Many2one(
        comodel_name="education.hostel.property",
        string="Property",
        related="room_id.property_id",
        store=True,
        readonly=True,
        tracking=True,
        help="Hostel building or property where the room is located.",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="enrollment_id.company_id",
        help="Educational institution or company owning this record.",
    )

    # ── 4. Computed Fields ────────────────────────────────────────────────
    hostel_fee = fields.Float(
        string="Hostel Fee",
        compute="_compute_hostel_fee",
        default=0.0,
        tracking=True,
        help="Total hostel fee amount per person",
    )
    fee_due = fields.Float(
        string="Fee Due",
        compute="_compute_fee_due",
        store=True,
        help="Total outstanding fee amount due for this allocation.",
    )

    _code_unique = models.Constraint(
        "UNIQUE(code, company_id)",
        "Allocation code must be unique",
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Create allocations and number them with the hostel allocation
        sequence.
        """
        sequence = self.env["ir.sequence"].sudo().search(
            [("code", "=", "hostel.allocation"),
             ("company_id", "=", self.env.company.id)])
        if not sequence:
            sequence.sudo().create({
                "code": "hostel.allocation",
                "name": "Allocation code",
                "prefix": "HA/%(year)s/",
                "padding": 5,
                "number_increment": 1,
                "number_next": 1,
                "company_id": self.env.company.id,
            })
        for vals in vals_list:
            if vals.get("code", "New") == "New":
                vals["code"] = sequence.next_by_code(
                    "hostel.allocation"
                ) or "New"
        return super().create(vals_list)

    # ── 5. Compute Methods ────────────────────────────────────────────────
    @api.depends("room_id.total_fee")
    def _compute_hostel_fee(self):
        """Compute fee for the room."""
        for rec in self:
            rec.hostel_fee = rec.room_id.total_fee if rec.room_id else 0.0

    @api.depends("invoice_ids.amount_residual", "invoice_ids.state")
    def _compute_fee_due(self):
        """Compute fee due for allocation."""
        for rec in self:
            rec.fee_due = sum(rec.invoice_ids.mapped("amount_residual"))

    # ── 6. Constrains Methods ─────────────────────────────────────────────
    @api.constrains("date_from", "date_to")
    def _check_dates(self):
        """The end date cannot be before the start date."""
        for rec in self:
            if rec.date_to and rec.date_from and rec.date_to < rec.date_from:
                raise ValidationError(
                    _("End date (%s) must be on or after start date (%s).",
                      rec.date_to, rec.date_from)
                )

    @api.constrains("room_id", "state")
    def _check_room_capacity(self):
        """Protect capacity when allocations are changed outside the UI."""
        for rec in self.filtered(
                lambda allocation: allocation.state == "confirmed"):
            room = rec.room_id
            if room.is_maintenance:
                raise ValidationError(
                    _("Room '%s' is under maintenance.", room.room_no)
                )
            confirmed_allocations = self.search_count([
                ("room_id", "=", room.id),
                ("state", "=", "confirmed"),
            ])
            if confirmed_allocations > room.capacity:
                raise ValidationError(
                    _("Room '%s' has reached its capacity.", room.room_no)
                )

    # ── 7. Action Methods ─────────────────────────────────────────────────
    def action_confirm(self):
        """Confirm an allocation if the room has a free bed."""
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only draft allocations can be confirmed."))

            # Check the student does not already have an active allocation
            duplicate = self.search([
                ("enrollment_id", "=", rec.enrollment_id.id),
                ("state", "=", "confirmed"),
                ("id", "!=", rec.id),
            ])
            if duplicate:
                raise UserError(
                    _("Student '%s' already has a confirmed hostel "
                      "allocation.",
                      rec.enrollment_id.display_name)
                )

            if rec.room_id.is_maintenance:
                raise UserError(
                    _("Room '%s' is under maintenance.", rec.room_id.room_no)
                )
            if rec.room_id.occupied_beds >= rec.room_id.capacity:
                raise UserError(
                    _("Room '%s' has reached its capacity.",
                      rec.room_id.room_no)
                )

            rec.state = "confirmed"
            rec.message_post(
                body=Markup(
                    _("Allocation confirmed. Room <b>%s</b> occupancy was "
                      "updated.",
                      rec.room_id.room_no))
            )

    def action_vacate(self):
        """Vacate allocation and update room occupancy."""
        for rec in self:
            if rec.state != "confirmed":
                raise UserError(
                    _("Only confirmed allocations can be vacated."))
            rec.state = "vacated"
            rec.message_post(
                body=Markup(
                    _("Allocation vacated. Room <b>%s</b> occupancy was "
                      "updated.",
                      rec.room_id.room_no))
            )

    def action_reset_draft(self):
        """Reset allocation back to draft."""
        for rec in self:
            if rec.state != "draft":
                rec.state = "draft"
                rec.message_post(body=_("Allocation reset to draft."))

    def action_create_invoice(self):
        """Create an invoice for this allocation."""
        self.ensure_one()
        invoice_id = self._create_invoice()
        return {
            "type": "ir.actions.act_window",
            "name": _("Hostel Invoice"),
            "view_mode": "form",
            "res_model": "account.move",
            "res_id": invoice_id,
            "target": "current",
        }

    # ── 8. Business / Cron / Private Helper Methods ───────────────────────
    def _create_invoice(self):
        """Create hostel fee invoice for this allocation."""
        self.ensure_one()
        product = self.env.ref(
            "education_financial_management.product_fee_hostel",
            raise_if_not_found=False)
        due_date = ((
                               self.previous_invoice_date or self.date_from)
                    + relativedelta(
            months=1))

        invoice = self.env["account.move"].create({
            "move_type": "out_invoice",
            "invoice_date": fields.Date.today(),
            "invoice_date_due": due_date,
            "partner_id": self.enrollment_id.student_partner_id.id,
            "invoice_type": "hostel_fee",
            "allocation_id": self.id,
            "invoice_line_ids": [fields.Command.create({
                "product_id": product.id if product else False,
                "name": _("Hostel Fee: Room %s", self.room_id.room_no or ""),
                "quantity": 1,
                "price_unit": self.room_id.total_fee,
                "price_subtotal": self.room_id.total_fee,
            })],
        })
        self.previous_invoice_date = invoice.invoice_date
        return invoice.id

    def _check_create_invoice(self):
        """Scheduled action to create periodic hostel invoices."""
        today = fields.Date.today()
        for rec in self.search([("state", "=", "confirmed")]):
            if rec.date_to and rec.date_to < today:
                continue
            if rec.date_from and today < rec.date_from:
                continue
            if not rec.previous_invoice_date:
                if today >= rec.date_from:
                    rec._create_invoice()
                continue
            next_invoice_date = rec.previous_invoice_date + relativedelta(
                months=1)
            if today < next_invoice_date:
                continue
            if rec.date_to and next_invoice_date > rec.date_to:
                continue
            rec._create_invoice()

    def _send_invoice_notification(self):
        """Send email notification when invoice is generated."""
        for rec in self:
            if rec.state != "confirmed":
                continue
            invoices = rec.invoice_ids.filtered(
                lambda inv:
                inv.state == "posted" and inv.payment_state == "not_paid"
            )
            if not invoices:
                continue
            rec.current_invoice_id = invoices[0].id
            template = self.env.ref("education_hostel.invoice_generated",
                                    raise_if_not_found=False)
            if template:
                template.send_mail(rec.id, force_send=True)

    def _send_overdue_notifications(self):
        """Send notifications for overdue hostel invoices."""
        today = fields.Date.today()
        allocations = self.search([("state", "=", "confirmed")])

        for rec in allocations:
            overdue_invoices = rec.invoice_ids.filtered(
                lambda inv: (
                        inv.state == "posted"
                        and inv.payment_state in ("not_paid", "partial")
                        and inv.invoice_date_due
                        and inv.invoice_date_due <= today
                )
            )
            if not overdue_invoices:
                continue

            rec.overdue_invoice_id = overdue_invoices[0].id
            _logger.info(
                "Sending overdue hostel fee notification for allocation %s ("
                "Invoice: %s)",
                rec.id, rec.overdue_invoice_id.id)
            template = self.env.ref("education_hostel.hostel_fee_overdue",
                                    raise_if_not_found=False)
            if template:
                template.send_mail(rec.id, force_send=True)
