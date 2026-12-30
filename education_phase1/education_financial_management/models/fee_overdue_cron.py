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
"""
edu.fee.overdue.cron — Daily cron: overdue fee reminders (S5-T05)
==================================================================
Finds all active enrollment invoices past due_date with unpaid balance
and sends an email reminder to the student's guardian.
"""
from odoo import models, fields, api, _


class EduFeeOverdueCron(models.AbstractModel):
    """Scheduled job that sends reminders for overdue student fees."""

    _name = "edu.fee.overdue.cron"
    _description = "Fee Overdue Cron"

    @api.model
    def _cron_send_overdue_reminders(self):
        """Called daily by ir.cron. Sends reminders for overdue fee
        invoices."""
        today = fields.Date.today()
        overdue_invoices = self.env["account.move"].search([
            ("move_type", "=", "out_invoice"),
            ("state", "=", "posted"),
            ("payment_state", "not in", ["paid", "in_payment"]),
            ("invoice_date_due", "<", today),
            ("enrollment_id", "!=", False),
        ])

        template = self.env.ref(
            "education_financial_management.mail_template_fee_overdue",
            raise_if_not_found=False,
        )

        sent = 0
        for invoice in overdue_invoices:
            enr = invoice.enrollment_id
            if not enr:
                continue
            # Update enrollment fee_state
            if enr.fee_state != "overdue":
                enr.fee_state = "overdue"

            if template and (
                    enr.guardian_partner_id or enr.student_partner_id
            ):
                try:
                    template.send_mail(invoice.id, force_send=False)
                    sent += 1
                except Exception:
                    pass

        return _("Overdue fee reminders queued for %d invoices.") % sent

    @api.model
    def _cron_auto_generate_scheduled_invoices(self):
        """Called daily by ir.cron. Auto-generates invoices for due
        installments on plans with auto_generate_invoices=True."""
        try:
            today = fields.Date.today()
            enrollments = self.env["education.enrollment"].search([
                ("state", "=", "active"),
                ("fee_plan_id.auto_generate_invoices", "=", True),
                ("student_partner_id", "!=", False),
            ])
            generated_count = 0
            for enr in enrollments:
                if not enr.installment_ids:
                    enr.action_sync_installments()

                due_installments = enr.installment_ids.filtered(
                    lambda i: (
                            (
                                not i.invoice_id
                                or i.invoice_id.state == "cancel")
                            and i.due_date
                            and i.due_date <= today
                    )
                )
                for inst in due_installments:
                    try:
                        inst.action_generate_invoice()
                        generated_count += 1
                    except Exception:
                        pass

            return _(
                "Auto-generated %d scheduled fee invoices.") % generated_count
        except Exception as e:
            print(e)
