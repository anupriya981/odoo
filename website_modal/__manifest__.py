# -*- coding: utf-8 -*-
{
    'name': 'Website Modal Demo',
    'version': '19.0.1.0.0',
    'category': 'Website',
    'summary': 'Demonstrates opening a modal by clicking a field in Odoo 19',
    'description': """
        This module demonstrates how to open a modal pop-up window when a user
        clicks on a field in Odoo 19. The example uses a Subscription form on
        the website where clicking the Location field opens a modal to select
        State and City. The selected values are then populated back in the
        Location field automatically.
    """,
    'author': 'Cybrosys Techno Solutions',
    'depends': ['website', 'base'],
    'data': [
        'views/templates.xml',
        'views/menu.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'website_modal/static/src/js/location_widget.js',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
