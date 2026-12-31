# -*- coding: utf-8 -*-
from odoo import api, fields, models

class SaleAdvancePaymentInv(models.TransientModel):
    _inherit = 'sale.advance.payment.inv'

    advance_payment_method = fields.Selection(
        selection='_get_advance_payment_methods',
    )

    def _get_advance_payment_methods(self):
        print('_get_advance_payment_methods',self.env.is_system())
        selection = [
            ('delivered', "Regular invoice"),
            ('percentage', "Down payment (percentage)"),
            ('fixed', "Down payment (fixed amount)"),
        ]
        # Check if user is in any of the allowed groups
        allowed_groups = [
            '__export__.res_groups_330_07bb1f5c',
            '__export__.res_groups_328_b691eb4d',
            '__export__.res_groups_326_a73c0406',
            '__export__.res_groups_327_9fd0b7ac'
        ]
        has_group = any(self.env.user.has_group(group) for group in allowed_groups)
        print('has_group',has_group)
        if not has_group:
            print('not')
            # Hide the 'Regular invoice' option
            selection = [
                ('percentage', "Down payment (percentage)"),
                ('fixed', "Down payment (fixed amount)"),
            ]
        return selection

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        print('default_get')
        if 'advance_payment_method' in fields_list:
            # if not self.env.is_system():
            allowed_groups = [
                '__export__.res_groups_330_07bb1f5c',
                '__export__.res_groups_328_b691eb4d',
                '__export__.res_groups_326_a73c0406',
                '__export__.res_groups_327_9fd0b7ac'
            ]
            has_group = any(self.env.user.has_group(group) for group in allowed_groups)
            if not has_group and res.get('advance_payment_method') == 'delivered':
                res['advance_payment_method'] = 'percentage'
        return res
