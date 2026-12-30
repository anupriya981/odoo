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
from odoo import models, fields, api, _
from odoo.exceptions import UserError


class Notification(models.Model):
    """Notification sent by email to partners and to the students of classes.
    """

    _name = 'edu.notification'

    name = fields.Char(
        stirng="Notification",
        required=True,
        help="Name of notification")
    to_partner_ids = fields.Many2many(
        string="To",
        comodel_name="res.partner",
        required=True)
    to_class_ids = fields.Many2many(
        string="To Class",
        comodel_name="education.class")
    to_cc_partner_ids = fields.Many2many(
        string="CC",
        comodel_name="res.partner",
        relation="notification_cc_partners")
    subject_id = fields.Char(
        string="Subject",
        help="Subject of the notification",
        required=True)
    body = fields.Html(
        string="Body",
        help="Body of the notification",
        required=True)
    is_scheduled = fields.Boolean(
        string="Scheduled",
        default=False)
    schedule_date = fields.Date(
        string="Scheduled Date",
        help="Date of scheduled notification")
    time = fields.Float(
        string="Time",
        help="Time of the scheduled notification")
    sent_date = fields.Datetime(
        string="Send Date",
        help="Date and time of the notification sent")
    template_id = fields.Many2one(
        comodel_name="mail.template",
        string="Mail Template",
        ondelete="set null",
    )
    state = fields.Selection([
        ("draft", "Draft"),
        ("scheduled", "Scheduled"),
        ("sent", "Sent"),
        ("cancel", "Cancel"),
    ], default="draft")
    res_company_id = fields.Many2one(
        "res.company",
        string="Institution Profile",
        default=lambda self: self.env.company.id,
        readonly=True,
    )

    # @api.onchange('to_class_ids',)
    # def _onchange_mass_mailing(self):
    #     self.ensure_one()
    #     if self.to_class_ids:
    #         partner_ids =[]
    #         for class_id in self.to_class_ids:
    #             [partner_ids.append(enrollment.student_partner_id.id) for
    #             enrollment in class_id.enrollment_ids]
    #         self.to_partner_ids = [fields.Command.set(partner_ids)]

    def action_schedule_notification(self):
        """Open the scheduler wizard to send this notification later."""
        return {
            'type': 'ir.actions.act_window',
            'name': 'Notification Scheduler',
            'res_model': 'edu.notification.scheduler',
            'target': 'new',
            'view_mode': 'form',
            'context': {'default_notification_id': self.id},
        }

    def action_send_notification(self):
        """Send each selected notification immediately."""
        for rec in self:
            rec._action_send_notification()

    def _action_send_notification(self):
        """Email the notification now and mark it as sent.

        Recipients are the selected partners plus the student partners of the
        selected classes; CC partners are copied. A ``UserError`` is raised
        when no recipient has an email address.
        """
        self.ensure_one()

        template = self.env.ref(
            "education_notification.notification_mail_template"
        )
        partner_ids = self.env["res.partner"]
        if self.to_partner_ids:
            partner_ids = self.to_partner_ids
        if self.to_class_ids:
            for class_id in self.to_class_ids:
                for enrollment in class_id.enrollment_ids:
                    partner_ids |= enrollment.student_partner_id

        email_to = ",".join(
            partner_ids
            .filtered(lambda partner: partner.email)
            .mapped("email")
        )
        if not email_to:
            raise UserError(
                _("None of the selected recipients have an email address on "
                  "file."))

        email_values = {
            "email_to": email_to,
            "email_cc": ",".join(
                self.to_cc_partner_ids
                .filtered(lambda partner: partner.email)
                .mapped("email")
            ),
        }

        template.send_mail(
            self.id,
            force_send=True,
            email_values=email_values,
        )

        self.write({
            "state": "sent",
            "sent_date": fields.Datetime.now(),
        })
