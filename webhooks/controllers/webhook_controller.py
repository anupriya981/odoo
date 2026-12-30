from odoo import http
from odoo.http import request
import json

class WebhookController(http.Controller):

    @http.route('/webhook/receive', type='json', auth='public', methods=['POST'], csrf=False)
    def receive_webhook(self, **kwargs):
        data = request.jsonrequest
        if data:
            # Process received data
            return {'status': 'success', 'message': 'Webhook received'}
        return {'status': 'error', 'message': 'No data received'}



