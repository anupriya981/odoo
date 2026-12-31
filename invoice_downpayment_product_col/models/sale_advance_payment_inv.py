# -*- coding: utf-8 -*-
from odoo import models


class SaleAdvancePaymentInv(models.TransientModel):
    _inherit = 'sale.advance.payment.inv'

    def _create_invoices(self, sale_orders):
        """Set context flag so account.tax splits downpayments per order line."""
        self = self.with_context(separate_downpayments_per_order_line=True)
        return super()._create_invoices(sale_orders)
