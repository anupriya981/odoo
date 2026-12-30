# -*- coding: utf-8 -*-
#############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2026-TODAY Cybrosys Technologies(<https://www.cybrosys.com>)
#    Author: Anupriya Ashok(<https://www.cybrosys.com>)
#
#    You can modify it under the terms of the GNU AFFERO
#    GENERAL PUBLIC LICENSE (AGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU AFFERO GENERAL PUBLIC LICENSE (AGPL v3) for more details.
#
#    You should have received a copy of the GNU AFFERO GENERAL PUBLIC LICENSE
#    (AGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
#############################################################################
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class SubscriptionRequest(models.Model):
    """New model subscription.request"""
    _name = "subscription.request"
    _description = "Subscription Request"
    _inherit = "mail.thread"
    _rec_name = "new_vehicle_id"

    customer_id = fields.Many2one('res.partner', string="Customer",
                                  help="Choose the customer for subscription "
                                       "request")
    sale_id = fields.Many2one('sale.order', string='sale', readonly=True,
                              help="Helps you to store sale order")
    refund_id = fields.Many2one('account.move', string='Refund', readonly=True)
    current_vehicle_id = fields.Many2one('fleet.vehicle',
                                         string="Current Vehicle",
                                         help="Currently using vehicle of "
                                              "customer will be set",
                                         required=True)
    new_vehicle_id = fields.Many2one('fleet.vehicle', string="New Vehicle"
                                     , domain="[('id', 'in', vehicle_ids)]",
                                     help="Can choose different vehicle "
                                          "with same model", required=True)
    vehicle_ids = fields.Many2many('fleet.vehicle',
                                   compute='_compute_vehicle_ids',
                                   help="Compute and can choose vehicle with "
                                        "satisfying domain ")
    reason_to_change = fields.Char(string="Reason", required=True,
                                   help="Reason for changing vehicle")
    state = fields.Selection(
        selection=[('to_approve', 'To Approve'),
                   ('approved', 'Approved'),
                   ], string='State', default='to_approve',
        help="States of subscription")
    is_subscription = fields.Boolean(string="Subscription",
                                     help="Online Subscriptions")

    @api.depends('current_vehicle_id')
    def _compute_vehicle_ids(self):
        """This method searches for vehicles with the same model and brand
        as the current vehicle, excluding the current vehicle itself."""
        for rec in self:
            if rec.current_vehicle_id and rec.current_vehicle_id.model_id:
                domain = [
                    ('model_id', '=', rec.current_vehicle_id.model_id.id),
                    ('id', '!=', rec.current_vehicle_id.id),
                ]
                if rec.current_vehicle_id.model_id.brand_id:
                    domain.append(('model_id.brand_id', '=',
                                   rec.current_vehicle_id.model_id.brand_id.id))
                rec.vehicle_ids = self.env['fleet.vehicle'].search(domain)
            else:
                rec.vehicle_ids = False

    def action_approve(self):
        """ Process the approval of the subscription request."""
        for rec in self:
            domain = [
                ('vehicle_id', '=', rec.current_vehicle_id.id),
                ('state', '=', 'subscribed'),
            ]
            if rec.customer_id:
                domain.append(('customer_id', '=', rec.customer_id.id))
            subscription = self.env['fleet.subscription'].search(domain, limit=1)
            if not subscription:
                raise UserError(_(
                    "No active subscription in 'Subscribed' state was found for vehicle '%s'. "
                    "A vehicle change request can only be approved if a corresponding active subscription exists."
                ) % rec.current_vehicle_id.name)
            subscription.write({
                'vehicle_id': rec.new_vehicle_id.id,
                'invisible_sub': True,
            })
            sale_order = subscription.sale_id
            if sale_order and sale_order.order_line:
                sale_order.order_line[0].name = rec.new_vehicle_id.name
            for inv in subscription.invoice_ids:
                if inv.invoice_line_ids:
                    inv.invoice_line_ids[0].name = rec.new_vehicle_id.name
            rec.write({'state': 'approved'})
