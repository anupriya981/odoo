from datetime import timedelta

from odoo import api, fields, models


class ApprovalRequest(models.Model):
    _inherit = "approval.request"

    purchasing_contact_id = fields.Many2one(
        'res.users',
        string="Purchase Contact",
        domain=lambda self: [
            (
                'group_ids',
                'in',
                self.env.ref(
                    'approval_customisation.group_purchase_contact'
                ).id
            )
        ]
    )

    total_requested_spend = fields.Float(
        string="Total Requested Spend",
        compute="_compute_total_requested_spend",
        store=True,
        readonly=True
    )

    @api.depends('product_line_ids.total')
    def _compute_total_requested_spend(self):
        for rec in self:
            rec.total_requested_spend = sum(
                rec.product_line_ids.mapped('total')
            )

    def action_confirm(self):
        res = super().action_confirm()

        for rec in self:
            purchase_contact = rec.purchasing_contact_id

            if purchase_contact:
                message = (
                    f"Approval has been requested: "
                    f"{rec.name} by "
                    f"{rec.request_owner_id.name}"
                )

                rec.message_post(
                    body=message,
                    partner_ids=[
                        purchase_contact.partner_id.id
                    ],
                    message_type='notification',
                    subtype_xmlid='mail.mt_note',
                )

        return res


    def action_approve(self, approver=None):
        res = super().action_approve(approver=approver)

        for rec in self:
            purchase_contact = rec.purchasing_contact_id

            if purchase_contact:
                activity_type = self.env.ref(
                    'mail.mail_activity_data_todo'
                )

                rec.activity_schedule(
                    activity_type_id=activity_type.id,
                    user_id=purchase_contact.id,
                    summary=(
                        f"Create Purchase Order for "
                        f"{rec.name} by "
                        f"{rec.request_owner_id.name}"
                    ),
                    date_deadline=(
                        fields.Date.today() +
                        timedelta(days=1)
                    )
                )

        return res
