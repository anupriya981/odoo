# -*- coding: utf-8 -*-
{
    'name': 'Approval Customisation',
    'version': '19.0.1.0.0',
    'summary': 'Customisations for Approval module',
    'description': """
        Approval Customisation Module
    """,
    'category': 'Approvals',
    'author': "The Lange Companies",
    'license': 'LGPL-3',
    'depends': ['base','approvals','approvals_purchase_stock'],
    'data': [
        'security/security.xml',
        'views/approval_request_view.xml',
    ],
    'installable': True,
    'application': False,
}