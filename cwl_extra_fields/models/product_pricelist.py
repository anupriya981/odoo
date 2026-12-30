# -*- coding: utf-8 -*-

from odoo import fields, models


class ProductPricelist(models.Model):
    _inherit = "product.pricelist"

    pricelist_type = fields.Selection(
        [
            ("wholesale", "Wholesale"),
            ("retail", "Retail"),
            ("rod_wholesale", "Rod WholeSale"),
            ("rod_retail", "Rod Retail"),
            ("other", "Other"),
        ],
        string="PriceList Type",
        default="other",
    )

