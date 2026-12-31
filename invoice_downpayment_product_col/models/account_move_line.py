# -*- coding: utf-8 -*-
from odoo import fields, models

class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'
    
    original_product_id = fields.Many2one('product.product', string="Original Product")
