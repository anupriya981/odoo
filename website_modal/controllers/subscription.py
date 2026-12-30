# -*- coding: utf-8 -*-
import logging
from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)


class SubscriptionController(http.Controller):

    @http.route('/subscription', type='http', auth='public', website=True)
    def show_subscription_form(self, **kw):
        """Render the subscription form with all states passed into context."""
        states = request.env['res.country.state'].sudo().search_read(
            [], ['id', 'name'], order='name asc'
        )
        return request.render('website_modal.subscription_form', {
            'all_states': states,
        })
