# -*- coding: utf-8 -*-
{
    'name': 'Budget Dashboard',
    'version': '19.0.1.0.0',
    'category': 'Project',
    'summary': 'Budget Analytics Dashboard inside Project Module',
    'description': """
        Displays a budget dashboard with budget, committed, and achieved amounts
        per project, department, and analytic plan dimensions.
    """,
    'author': "The Lange Companies",
    'depends': [
        'project',
        'analytic',
        'purchase',
        'account',
        'web',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/budget_dashboard_views.xml',
        'views/project_menu.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'budget_detailed_dashboard/static/src/css/budget_dashboard.css',
            'budget_detailed_dashboard/static/src/xml/budget_dashboard.xml',
            'budget_detailed_dashboard/static/src/js/budget_dashboard.js',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
