# -*- coding: utf-8 -*-

from odoo import fields, models


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    internal_reference = fields.Char(
        string="Internal Reference",
        related="product_id.default_code",
        readonly=True,
    )
    product_barcode = fields.Char(
        string="Barcode",
        related="product_id.barcode",
        readonly=True,
    )
    product_packaging_id = fields.Many2one(
        "uom.uom",
        string="Packaging",
    )
    product_packaging_qty = fields.Float(
        string="Number of Case",
        default=0.0,
    )
