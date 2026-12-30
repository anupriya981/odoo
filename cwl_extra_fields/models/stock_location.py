# -*- coding: utf-8 -*-

from odoo import api, fields, models


class StockLocation(models.Model):
    _inherit = "stock.location"

    valuation_currency_id = fields.Many2one(
        "res.currency",
        string="Currency",
        compute="_compute_valuation_currency_id",
        readonly=True,
    )
    total_retail_valuation = fields.Monetary(
        string="Total Retail Valuation",
        currency_field="valuation_currency_id",
        compute="_compute_total_valuations",
        readonly=True,
    )
    total_wholesale_valuation = fields.Monetary(
        string="Total WholeSale Valuation",
        currency_field="valuation_currency_id",
        compute="_compute_total_valuations",
        readonly=True,
    )

    @api.depends("company_id")
    def _compute_valuation_currency_id(self):
        for rec in self:
            rec.valuation_currency_id = rec.company_id.currency_id or self.env.company.currency_id

    def _compute_total_valuations(self):
        Quant = self.env["stock.quant"].sudo()
        for rec in self:
            domain = [
                ("location_id", "child_of", rec.id),
                ("product_id", "!=", False),
                ("quantity", ">", 0),
            ]
            if rec.company_id:
                domain.append(("company_id", "=", rec.company_id.id))
            quants = Quant.search(domain)
            rec.total_retail_valuation = sum(quants.mapped(lambda q: q.quantity * q.product_id.lst_price))
            rec.total_wholesale_valuation = sum(quants.mapped(lambda q: q.quantity * q.product_id.standard_price))

