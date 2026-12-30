# -*- coding: utf-8 -*-
{
    'name': 'ORM Interaction Demo',
    'version': '19.0.1.0.0',
    'summary': 'Demonstrates ORM calls from the Interaction class in Odoo 19',
    'description': """
        This module demonstrates how to use the Interaction class in Odoo 19
        to make ORM calls from the frontend JavaScript layer.
        It fetches sale orders using orm.searchRead inside willStart()
        and renders them on a public website page using a QWeb template.
    """,
    'category': 'Website',
    'website': 'https://www.cybrosys.com',
    'license': 'LGPL-3',
    'depends': ['base', 'website', 'sale'],
    'data': [
        'views/website/website_views.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'orm_interaction_demo/static/src/js/demo_interaction.js',
            'orm_interaction_demo/static/src/xml/sale_order_template.xml',
        ],
    },
    'application': True,
    'installable': True,
    'auto_install': False,
}
