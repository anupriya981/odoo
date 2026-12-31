# -*- coding: utf-8 -*-
from odoo import models

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _prepare_down_payment_line_values_from_base_line(self, base_line):
        res = super()._prepare_down_payment_line_values_from_base_line(base_line)

        sol_id = base_line.get('_sol_id')
        if sol_id:
            sol = self.env['sale.order.line'].browse(int(sol_id))
            if sol.exists() and sol.product_id:
                res['original_product_id'] = sol.product_id.id
        return res
