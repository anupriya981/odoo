from odoo import http
from odoo.http import request

class BeautyShopController(http.Controller):

    @http.route(['/beauty/success'], type='http', auth="public", website=True)
    def beauty_success(self, **kw):
        # Render a custom success page or just redirect to homepage
        return request.redirect('/contact-us-thanks')

    @http.route(['/contact-us-thanks'], type='http', auth="public", website=True)
    def beauty_contact_thanks(self, **kw):
        return request.render("website_theme_beauty_shop.beauty_success_page")
