# -*- coding: utf-8 -*-
{
    'name': 'Debug Log Demo',
    'version': '19.0.1.0.0',
    'summary': 'Demonstrate and test Odoo 19 debug logging levels.',
    'description': """
        This module provides a UI with buttons to trigger different 
        Odoo log levels (INFO, DEBUG, WARNING, ERROR, SQL).
        Useful for developers to see how logs appear in the terminal or log file.
    """,
    'category': 'Development Tools',
    'author': 'Cybrosys Technologies',
    'website': 'https://www.cybrosys.com',
    'license': 'LGPL-3',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/debug_log_demo_views.xml',
    ],
    'installable': True,
    'application': True,
}
