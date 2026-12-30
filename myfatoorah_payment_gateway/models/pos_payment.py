from odoo import api, fields, models


class PosPayment(models.Model):
    _inherit = 'pos.payment'

    myfatoorah_invoice_id = fields.Char('MyFatoorah Invoice ID', readonly=True, copy=False)

    myfatoorah_status = fields.Char('MyFatoorah Status', readonly=True, copy=False)

    @api.model
    def _get_additional_payment_fields(self):
        return super()._get_additional_payment_fields() + ['myfatoorah_invoice_id', 'myfatoorah_status']
