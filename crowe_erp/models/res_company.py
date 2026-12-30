from odoo import fields, models


class InheritResCompany(models.Model):
    _inherit = 'res.company'

    bank_details = fields.Text("Bank Details")
    cr_no = fields.Char("C.R No")
    tax_card_no = fields.Char("Tax Card No")
