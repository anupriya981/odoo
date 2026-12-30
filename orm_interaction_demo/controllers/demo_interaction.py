# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request


class DemoInteractionController(http.Controller):

    @http.route('/interactions', type='http', auth='user', website=True)
    def fetch_sale_order(self):
        """Render the website page that demonstrates the Interaction class
        fetching sale orders via ORM from the frontend."""
        return request.render('orm_interaction_demo.my_simple_page')
