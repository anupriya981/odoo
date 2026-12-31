from odoo import api, fields, models, tools, _


class ApprovalProductLine(models.Model):
    _inherit = 'approval.product.line'

    eng_rev = fields.Char(string="Eng. Rev #")
    need_by_date = fields.Date(string="Need by date")

    price_per_unit = fields.Float(
        string="Price per Unit",
        related='product_id.lst_price',
        readonly=False
    )

    total = fields.Float(
        string="Total",
        compute='_compute_total',
        store=True,
        readonly=True
    )

    @api.depends('quantity', 'price_per_unit')
    def _compute_total(self):
        for rec in self:
            rec.total = rec.quantity * rec.price_per_unit
