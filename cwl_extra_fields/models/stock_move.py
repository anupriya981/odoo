# -*- coding: utf-8 -*-

from odoo import api, fields, models


class StockMove(models.Model):
    _inherit = "stock.move"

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
    product_expiry_date = fields.Date(
        string="Product Expiry",
        related="product_id.product_tmpl_id.expiry_date",
        readonly=True,
    )
    pricelist_id = fields.Many2one(
        "product.pricelist",
        string="Pricelist",
    )
    currency_id = fields.Many2one(
        "res.currency",
        string="Currency",
        compute="_compute_currency_id",
        readonly=True,
    )
    unit_price = fields.Monetary(
        string="Unit Price",
        currency_field="currency_id",
        compute="_compute_prices",
        readonly=True,
    )
    delivered_qty = fields.Float(
        string="Done",
        compute="_compute_prices",
        readonly=True,
    )
    discount_pct = fields.Float(string="Disc.%", default=0.0)
    tax_display = fields.Char(
        string="Taxes",
        compute="_compute_prices",
        readonly=True,
    )
    tax_amount = fields.Monetary(
        string="Tax Amount",
        currency_field="currency_id",
        compute="_compute_prices",
        readonly=True,
    )
    subtotal = fields.Monetary(
        string="Subtotal",
        currency_field="currency_id",
        compute="_compute_prices",
        readonly=True,
    )

    @api.depends("company_id")
    def _compute_currency_id(self):
        for rec in self:
            rec.currency_id = rec.company_id.currency_id or self.env.company.currency_id

    @api.onchange("product_id")
    def _onchange_product_id_set_pricelist(self):
        for rec in self:
            if rec.product_id and not rec.pricelist_id:
                rec.pricelist_id = rec.product_id.product_tmpl_id.default_pricelist_id

    @api.depends("product_id", "pricelist_id", "product_uom_qty", "quantity", "state", "currency_id", "discount_pct")
    def _compute_prices(self):
        for rec in self:
            if not rec.product_id:
                rec.unit_price = 0.0
                rec.delivered_qty = 0.0
                rec.tax_display = False
                rec.tax_amount = 0.0
                rec.subtotal = 0.0
                continue
            qty = rec.quantity if rec.state == "done" else rec.product_uom_qty
            qty = qty or 0.0
            price = rec.product_id.lst_price
            if rec.pricelist_id:
                try:
                    price = rec.pricelist_id._get_product_price(rec.product_id, qty or 1.0, currency=rec.currency_id)
                except TypeError:
                    try:
                        price = rec.pricelist_id._get_product_price(rec.product_id, qty or 1.0)
                    except Exception:
                        price = rec.product_id.lst_price
                except Exception:
                    price = rec.product_id.lst_price
            rec.unit_price = price
            rec.delivered_qty = rec.quantity or 0.0
            discount_factor = 1.0 - ((rec.discount_pct or 0.0) / 100.0)
            unit_after_discount = price * discount_factor
            rec.subtotal = unit_after_discount * qty

            taxes = rec.product_id.taxes_id.filtered(lambda t: not rec.company_id or t.company_id == rec.company_id)
            rec.tax_display = ", ".join(taxes.mapped("name")) if taxes else ""
            if taxes:
                taxes_res = taxes.compute_all(unit_after_discount, currency=rec.currency_id, quantity=qty, product=rec.product_id)
                rec.tax_amount = taxes_res.get("total_included", 0.0) - taxes_res.get("total_excluded", 0.0)
            else:
                rec.tax_amount = 0.0
