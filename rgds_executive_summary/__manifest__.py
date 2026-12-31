# -*- coding: utf-8 -*-
{
    'name': 'RGDS Executive Summary',
    'version': '19.0.1.0.0',
    'summary': 'RGDS Executive Summary report',
    'category': 'Sales/CRM',
    'author':'The Lange Companies',
    'depends': ['base', 'sale_management'],
    'data': [
        'views/dashboard_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'rgds_executive_summary/static/src/js/dashboard.js',
            'rgds_executive_summary/static/src/js/sales_graph.js',
            'rgds_executive_summary/static/src/js/revenue_graph.js',
            'rgds_executive_summary/static/src/js/inventory_demand_graph.js',
            'rgds_executive_summary/static/src/xml/dashboard.xml',
            'rgds_executive_summary/static/src/xml/sales_graph.xml',
            'rgds_executive_summary/static/src/xml/revenue_graph.xml',
            'rgds_executive_summary/static/src/xml/inventory_demand_graph.xml',
            'rgds_executive_summary/static/src/css/dashboard.css',
            'web/static/lib/Chart/Chart.js',
        ],
    },
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
}
