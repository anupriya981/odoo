# -*- coding: utf-8 -*-
{
    'name': 'Purchase Summary Report Dashboard',
    'version': '19.0.1.0.0',
    'category': 'Purchases',
    'summary': 'Custom Owl dashboard for Purchase reporting',
    'description': 'Purchase reporting dashboard with summary tiles and detailed order list.',
    'author': 'The Lange Companies',
    'depends': ['web', 'purchase'],
    'data': [
        'security/ir.model.access.csv',
        'views/purchase_summary_dashboard_actions.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'purchase_summary_report/static/src/css/purchase_summary_dashboard.css',
            'purchase_summary_report/static/src/js/purchase_summary_dashboard.js',
            'purchase_summary_report/static/src/xml/purchase_summary_dashboard.xml',
        ],
    },
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
