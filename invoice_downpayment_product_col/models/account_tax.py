# -*- coding: utf-8 -*-
from odoo import models

class AccountTax(models.Model):
    _inherit = 'account.tax'

    def _prepare_down_payment_lines(self, base_lines, company, amount_type,
                                    amount, computation_key='down_payment',
                                    grouping_function=None):
        if self.env.context.get('separate_downpayments_per_order_line'):
            def custom_grouping(bl):
                p_id = False
                if bl.get('product_id'):
                    p_id = bl['product_id'].id if hasattr(bl['product_id'], 'id') else bl['product_id']
                elif bl.get('record') and hasattr(bl['record'], 'product_id'):
                    p_id = bl['record'].product_id.id

                return {'_original_product_id': p_id, '_sol_id': bl.get('id', id(bl))}
            grouping_function = custom_grouping
        return super()._prepare_down_payment_lines(
            base_lines, company, amount_type, amount,
            computation_key=computation_key,
            grouping_function=grouping_function,
        )
