# -*- coding: utf-8 -*-
from odoo import api, fields, models,_


class ProductKit(models.Model):
   _name = 'product.kit'
   _inherits = {'product.template': 'product_template_id'}
   _description = 'Product Package'
   _inherit = ['mail.thread', 'mail.activity.mixin']

   product_template_id = fields.Many2one('product.template',string='Related_product_id',auto_join=True,
                            index=True, ondelete="cascade", required=True)
   product_bundle_ok = fields.Boolean(string='Can be Packaged',store=True)
   calculated_package_price = fields.Boolean(string='Packaged Price')
