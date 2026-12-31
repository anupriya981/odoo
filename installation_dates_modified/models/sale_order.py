# -*- coding: utf-8 -*-

import logging
from markupsafe import Markup
from odoo import api, models

_logger = logging.getLogger(__name__)

# Email used to identify the Installation Coordinator (Jessica Kelly)
COORDINATOR_EMAIL = 'jessicak@redguard.com'

# Fields to track – mapping field_name → human-readable label
TRACKED_FIELDS = {
    'installer': 'Installer',
    'est_installation_date': 'Est. Install Date',
    'actual_install_dare': 'Actual Install Date',
}


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def write(self, vals):
        # Only proceed if any tracked field is being written
        tracked_keys = set(vals.keys()) & set(TRACKED_FIELDS.keys())
        if not tracked_keys:
            return super().write(vals)

        # Skip notification if the current user IS the coordinator
        current_user = self.env.user
        if current_user.email and current_user.email.lower() == COORDINATOR_EMAIL.lower():
            return super().write(vals)

        # Capture old values before the write
        old_values = {}
        for order in self:
            old_values[order.id] = {
                field: order[field] for field in tracked_keys
            }
        result = super().write(vals)

        # Find Jessica Kelly's partner for notification
        coordinator_partner = self.env['res.partner'].sudo().search(
            [('email', '=ilike', COORDINATOR_EMAIL)], limit=1
        )

        # Send notifications for each modified order
        for order in self:
            old = old_values.get(order.id, {})
            change_lines = Markup('')
            for field in tracked_keys:
                old_val = old.get(field)
                new_val = order[field]
                if old_val != new_val:
                    label = TRACKED_FIELDS[field]
                    old_display = old_val if old_val else '(empty)'
                    new_display = new_val if new_val else '(empty)'
                    change_lines += Markup(
                        '<li><b>%s</b>: %s → %s</li>'
                    ) % (label, old_display, new_display)

            if change_lines:
                subject = (
                    f"Please review updated installation details "
                    f"for {order.name}"
                )
                body = Markup(
                    '<p>The following installation details on '
                    '<b>%s</b> have been updated by '
                    '<b>%s</b>:</p>'
                    '<ul>%s</ul>'
                    '<p>Please review and take any necessary action.</p>'
                ) % (order.name, current_user.name, change_lines)
                order.message_post(
                    body=body,
                    subject=subject,
                    partner_ids=coordinator_partner.ids,
                    message_type='notification',
                    subtype_xmlid='mail.mt_note',
                )

        return result
