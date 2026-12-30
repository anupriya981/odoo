import requests
from odoo import models
import logging
_logger = logging.getLogger(__name__)

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def create(self, vals):
        order = super(SaleOrder, self).create(vals)

        webhook_url = "http://localhost:8019/webhook"

        payload = {
            "order_id": order.id,
            "customer": order.partner_id.name,
            "total": order.amount_total
        }
        _logger.info("Webhook Sending: %s", payload)

        try:
            requests.post(webhook_url, json=payload)
        except Exception:
            _logger.error("Webhook failed: %s", str(e))

        return order
