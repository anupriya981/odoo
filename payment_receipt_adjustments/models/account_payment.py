# -*- coding: utf-8 -*-
from odoo import models, fields,_


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    def _compute_payment_receipt_title(self):
        """ To override in order to change the title displayed on the payment receipt report """
        self.payment_receipt_title = _('Payment Remittance')