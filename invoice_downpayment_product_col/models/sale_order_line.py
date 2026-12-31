# -*- coding: utf-8 -*-
from odoo import fields, models

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'
    
    original_product_id = fields.Many2one('product.product', string="Original Product")
    
    def _prepare_invoice_line(self, **optional_values):
        res = super(SaleOrderLine, self)._prepare_invoice_line(**optional_values)
        if self.original_product_id:
            res['original_product_id'] = self.original_product_id.id
        return res
