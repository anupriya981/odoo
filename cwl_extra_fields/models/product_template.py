# -*- coding: utf-8 -*-

from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    default_pricelist_id = fields.Many2one(
        "product.pricelist",
        string="Default Pricelist",
    )
    pricelist_price = fields.Float(
        string="Pricelist",
        related="list_price",
        readonly=False,
    )
    x_studio_size = fields.Char(string="Size")
    location_id = fields.Many2one('stock.location', string="Location")
    expiry_date = fields.Date(string="Expiry Date")
