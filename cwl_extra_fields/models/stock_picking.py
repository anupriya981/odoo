# -*- coding: utf-8 -*-

from odoo import api, fields, models


class StockPicking(models.Model):
    _inherit = "stock.picking"

    transfer_currency_id = fields.Many2one(
        "res.currency",
        string="Currency",
        compute="_compute_transfer_totals",
        readonly=True,
    )
    amount_untaxed = fields.Monetary(
        string="Untax Amount",
        currency_field="transfer_currency_id",
        compute="_compute_transfer_totals",
        readonly=True,
    )
    amount_tax = fields.Monetary(
        string="Tax Amount",
        currency_field="transfer_currency_id",
        compute="_compute_transfer_totals",
        readonly=True,
    )
    amount_total = fields.Monetary(
        string="Grand Total",
        currency_field="transfer_currency_id",
        compute="_compute_transfer_totals",
        readonly=True,
    )

    @api.depends("move_ids.subtotal", "move_ids.tax_amount", "company_id")
    def _compute_transfer_totals(self):
        for picking in self:
            currency = picking.company_id.currency_id or self.env.company.currency_id
            untaxed = sum(picking.move_ids.mapped("subtotal"))
            tax = sum(picking.move_ids.mapped("tax_amount"))
            picking.transfer_currency_id = currency
            picking.amount_untaxed = untaxed
            picking.amount_tax = tax
            picking.amount_total = untaxed + tax
