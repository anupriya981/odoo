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
"""Student Transport Assignment Model."""

from dateutil.relativedelta import relativedelta

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

SCHEDULE_DELTAS = {
    "month": relativedelta(months=1),
    "quarter": relativedelta(months=3),
    "semester": relativedelta(months=6),
    "annual": relativedelta(months=12),
}


class EducationTransportAssignment(models.Model):
    """Links a student enrollment to a transport route/stop for a given
    academic year."""

    # ── Model Attributes
    # ──────────────────────────────────────────────────────
    _name = "education.transport.assignment"
    _description = "Student Transport Assignment"
    _order = "academic_year_id desc, route_id, stop_id"
    _rec_name = "student_name"
    _check_company_auto = True

    # ── 1. Special Fields
    # ─────────────────────────────────────────────────────
    active = fields.Boolean(
        string="Active",
        default=True,
        help="Set to false to archive the transport assignment.",
    )
    state = fields.Selection(
        selection=[
            ("active", "Active"),
            ("inactive", "Inactive"),
        ],
        string="State",
        default="active",
        required=True,
        help="Status of the student transport assignment.",
    )

    # ── 2. Basic Fields
    # ───────────────────────────────────────────────────────
    schedule_type = fields.Selection(
        selection=[
            ("month", "Monthly"),
            ("quarter", "Quarterly"),
            ("semester", "Semester Wise"),
            ("annual", "Annually"),
        ],
        string="Fee Plan",
        default="month",
        help="Frequency for generating transport fee invoices.",
    )
    from_date = fields.Date(
        string="From Date",
        default=fields.Date.today,
        help="Start date from which transport service begins.",
    )
    next_invoice_date = fields.Date(
        string="Next Invoice Date",
        help="Scheduled date for generating the next transport invoice.",
    )
    previous_invoice_date = fields.Date(
        string="Previous Invoice Date",
        help="Date on which the last transport invoice was created.",
    )

    # ── 3. Relational Fields
    # ──────────────────────────────────────────────────
    enrollment_id = fields.Many2one(
        comodel_name="education.enrollment",
        string="Enrollment",
        required=True,
        ondelete="restrict",
        index=True,
        help="Student enrollment record for this assignment.",
    )
    route_id = fields.Many2one(
        comodel_name="education.transport.route",
        string="Route",
        required=True,
        ondelete="restrict",
        check_company=True,
        help="Assigned transport route.",
    )
    stop_id = fields.Many2one(
        comodel_name="education.transport.stop",
        string="Stop",
        required=True,
        ondelete="restrict",
        domain="[('route_id', '=', route_id)]",
        check_company=True,
        help="Designated pickup and drop-off stop on the route.",
    )
    academic_year_id = fields.Many2one(
        comodel_name="education.academic.year",
        string="Academic Year",
        required=True,
        ondelete="restrict",
        index=True,
        check_company=True,
        help="Academic year for which transport is assigned.",
    )
    invoice_ids = fields.One2many(
        comodel_name="account.move",
        inverse_name="assignment_id",
        string="Invoices",
        help="Transport fee invoices generated for this assignment.",
    )
    current_invoice_id = fields.Many2one(
        comodel_name="account.move",
        string="Current Invoice",
        help="Most recently generated transport invoice.",
    )
    overdue_invoice_id = fields.Many2one(
        comodel_name="account.move",
        string="Due Invoice",
        help="Outstanding or overdue transport invoice.",
    )

    # ── 4. Related & Computed Fields
    # ──────────────────────────────────────────
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="enrollment_id.company_id",
        help="Educational institution or company owning this record.",
    )
    student_name = fields.Char(
        string="Student Name",
        related="enrollment_id.student_name",
        store=True,
        readonly=True,
        help="Name of the student assigned to transport.",
    )
    class_id = fields.Many2one(
        comodel_name="education.class",
        string="Class / Section",
        related="enrollment_id.class_id",
        store=True,
        readonly=True,
        help="Class section of the enrolled student.",
    )
    transport_fee = fields.Float(
        string="Transport Fee",
        related="stop_id.fee",
        help="Transport fee applicable for the assigned stop.",
    )

    # ── 5. Constraints
    # ────────────────────────────────────────────────────────
    _enrollment_year_uniq = models.Constraint(
        "UNIQUE(enrollment_id, academic_year_id)",
        "A student can only have one transport assignment per academic year.",
    )

    @api.constrains("route_id", "stop_id")
    def _check_route_stop(self):
        """The selected stop must belong to the selected route."""
        for rec in self:
            if rec.stop_id and rec.stop_id.route_id != rec.route_id:
                raise ValidationError(
                    _("The selected stop '%(stop)s' does not belong to route "
                      "'%(route)s'.")
                    % {"stop": rec.stop_id.name, "route": rec.route_id.name}
                )

    # ── 6. Onchange Methods
    # ───────────────────────────────────────────────────
    @api.onchange("active")
    def _onchange_active(self):
        """Keep the state in line with the active flag."""
        self.state = "active" if self.active else "inactive"

    @api.onchange("route_id")
    def _onchange_route_id(self):
        """Clear the stop when it does not belong to the new route."""
        if self.stop_id and self.stop_id.route_id != self.route_id:
            self.stop_id = False

    @api.onchange("route_id", "enrollment_id")
    def _onchange_route_and_enrollment(self):
        """Link the student's enrollment to the route's enrollments."""
        print(self.route_id, self.enrollment_id)
        if self.route_id and self.enrollment_id:
            print("adsfasdfas")
            self.route_id.enrollment_ids = [
                fields.Command.link(self.enrollment_id.id)]

    # ── 7. CRUD Overrides
    # ─────────────────────────────────────────────────────
    def write(self, vals):
        """Keep ``active`` and ``state`` in sync when either one is written.
        """
        if "active" in vals and "state" not in vals:
            vals["state"] = "active" if vals["active"] else "inactive"
        elif "state" in vals and "active" not in vals:
            vals["active"] = vals["state"] == "active"
        return super().write(vals)

    # ── 8. Action Methods
    # ─────────────────────────────────────────────────────
    def action_create_invoice(self):
        """Create and open invoice for the transport assignment."""
        self.ensure_one()
        invoice_id = self._create_invoice()
        return {
            "type": "ir.actions.act_window",
            "name": _("Transportation Invoice"),
            "res_model": "account.move",
            "res_id": invoice_id,
            "view_mode": "form",
            "target": "current",
        }

    # ── 9. Business & Cron Methods
    # ────────────────────────────────────────────
    def _invoice_cron(self):
        """Automated monthly cron job to generate invoices and send
        notifications."""
        today = fields.Date.today()
        assignments = self.search([
            ("active", "=", True),
            ("state", "=", "active"),
        ])

        for rec in assignments:
            if not rec.previous_invoice_date:
                rec._create_invoice()
                continue
            if not rec.next_invoice_date or today < rec.next_invoice_date:
                continue
            rec._create_invoice()

        assignments._send_transport_fee_notification()
        assignments._send_transport_fee_due_notification()

    def _send_transport_fee_notification(self):
        """Notify about posted, unpaid transportation fee invoices."""
        template = self.env.ref(
            "education_transport.transport_fee_notification",
            raise_if_not_found=False,
        )
        if not template:
            return

        for rec in self:
            invoices = rec.invoice_ids.filtered(
                lambda inv:
                inv.state == "posted" and inv.payment_state == "not_paid"
            )
            if not invoices:
                continue
            latest_invoice = invoices.sorted("invoice_date", reverse=True)[0]
            if rec.current_invoice_id == latest_invoice:
                continue
            rec.current_invoice_id = latest_invoice.id
            template.send_mail(rec.id, force_send=True)

    def _send_transport_fee_due_notification(self):
        """Send notifications for overdue transportation fee invoices."""
        template = self.env.ref(
            "education_transport.transport_fee_due_notification",
            raise_if_not_found=False,
        )
        if not template:
            return

        today = fields.Date.today()
        for rec in self:
            overdue_invoices = rec.invoice_ids.filtered(
                lambda inv:
                inv.state == "posted"
                and inv.payment_state in ("not_paid", "partial")
                and inv.invoice_date_due
                and inv.invoice_date_due <= today
            )
            if not overdue_invoices:
                continue
            latest_overdue = overdue_invoices.sorted("invoice_date_due")[0]
            if rec.overdue_invoice_id == latest_overdue:
                continue
            rec.overdue_invoice_id = latest_overdue.id
            template.send_mail(rec.id, force_send=True)

    def _get_due_date(self):
        """Calculate next due date based on schedule_type."""
        due_date = (
            self.next_invoice_date
            if self.next_invoice_date
            else self.previous_invoice_date
            if self.previous_invoice_date
            else self.from_date or fields.Date.today()
        )
        return due_date + SCHEDULE_DELTAS.get(self.schedule_type,
                                              relativedelta(months=1))

    def _create_invoice(self):
        """Create a single transportation fee customer invoice."""
        self.ensure_one()
        partner = self.enrollment_id.student_partner_id
        if not partner:
            raise UserError(
                _("Student '%s' does not have an associated partner to "
                  "invoice.")
                % self.student_name
            )

        product = self.env.ref(
            "education_financial_management.product_fee_transport",
            raise_if_not_found=False,
        )
        if not product:
            raise UserError(_("Transport fee product is not configured."))

        due_date = self._get_due_date()
        invoice_date = (self.next_invoice_date or self.from_date or
                        fields.Date.today())
        component = self.env["education.fee.component.type"].search(
            [("application_type", "=", "transport")],
            limit=1,
        )

        invoice_id = self.env["account.move"].create({
            "move_type": "out_invoice",
            "invoice_date": invoice_date,
            "partner_id": partner.id,
            "invoice_date_due": due_date,
            "fee_component_ids": [
                fields.Command.link(component.id)] if component else [],
            "invoice_type": "transportation_fee",
            "assignment_id": self.id,
            "invoice_line_ids": [
                fields.Command.create({
                    "product_id": product.id,
                    "name": _("Transportation fee"),
                    "quantity": 1,
                    "price_unit": self.transport_fee,
                    "price_subtotal": self.transport_fee,
                })
            ],
        })

        self.invoice_ids = [fields.Command.link(invoice_id.id)]
        self.next_invoice_date = due_date
        self.previous_invoice_date = invoice_id.invoice_date
        return invoice_id.id
