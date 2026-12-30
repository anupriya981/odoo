# -*- coding: utf-8 -*-

from odoo import http


class MyController(http.Controller):

    @http.route('/my/dashboard', type='http', auth='user')
    def dashboard(self):
        """
        Session data is automatically cached and available.
        No database queries needed for user context.
        """
        user = http.request.env.user
        company = http.request.env.company
        preferences = http.request.session.get('user_preferences', {})

        return http.request.render('my_module.dashboard_template', {
            'user_name': user.name,
            'company_name': company.name,
            'preferences': preferences,
        })

