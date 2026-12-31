# -*- coding: utf-8 -*-
from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class AccountMove(models.Model):
    _inherit = 'account.move'

    bill_hold = fields.Boolean(
        string='Hold for Payment',
        help='If checked, this vendor bill cannot be paid until the hold is removed.'
    )
    status_in_payment = fields.Selection(
        selection_add=[
            ('hold', 'On Hold')
        ],
        ondelete={
            'hold': 'cascade',
        },
    )
    status_in_payment_prev = fields.Selection(
        selection=lambda self: self._fields['status_in_payment'].selection,
        string='Previous Status In Payment',
        copy=False
    )

    def action_hold_bill(self):
        for move in self:
            if move.move_type not in ['in_invoice', 'in_refund']:
                continue
            if move.status_in_payment != 'hold':
                move.status_in_payment_prev = move.status_in_payment
            move.status_in_payment = 'hold'
            move.bill_hold = True

    def action_unhold_bill(self):
        for move in self:
            if move.move_type not in ['in_invoice','in_refund']:
                continue
            move.status_in_payment = move.status_in_payment_prev or False
            move.status_in_payment_prev = False
            move.bill_hold = False

    @api.depends('payment_state', 'state')
    def _compute_status_in_payment(self):
        for move in self:
            if not move.bill_hold:
                move.status_in_payment = move.state if move.state in ('draft',
                                                                      'cancel') else move.payment_state
            else:
                move.status_in_payment = 'hold'

    def action_register_payment(self):
        for move in self:
            if move.move_type == 'in_invoice' and move.status_in_payment == 'hold':
                raise ValidationError(
                    _("You cannot register a payment because this bill is on hold."))
        return super().action_register_payment()

    def action_force_register_payment(self):
        for move in self:
            if move.move_type == 'in_invoice' and move.status_in_payment == 'hold':
                raise ValidationError(
                    _("You cannot register a payment because this bill is on hold."))
        return super(AccountMove,self).action_force_register_payment()
