# -*- coding: utf-8 -*-
{
    'name': 'Check Register Report',
    'version': '1.0',
    'summary': 'Simplified Check Register List View',
    'description': 'Provides a standard Odoo list view for the Check Register based on specific SQL query.',
    'author': 'The Lange Companies',
    'depends': ['account', 'account_reports'],
    'data': [
        'security/ir.model.access.csv',
        'views/check_register_view.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
