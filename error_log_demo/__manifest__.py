# -*- coding: utf-8 -*-
{
    'name': 'Error Log Demo',
    'version': '19.0.1.0.0',
    'category': 'Tools',
    'summary': 'Demonstrate Odoo 19 Error Log Levels using Sale Orders',
    'description': """
        This module demonstrates all Odoo 19 log levels (DEBUG, INFO, WARNING,
        ERROR, CRITICAL) and common exception types (UserError, ValidationError,
        AccessError, ValueError) in the context of a Sale Order.
        Useful for blog screenshots and developer training.
    """,
    'author': 'Cybrosys Technologies',
    'website': 'https://www.cybrosys.com',
    'license': 'LGPL-3',
    'depends': ['sale'],
    'data': [
        'security/ir.model.access.csv',
        'views/sale_order_log_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
