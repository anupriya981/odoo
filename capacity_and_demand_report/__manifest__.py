# -*- coding: utf-8 -*-
{
    'name': 'Capacity And Demand Report Dashboard',
    'version': '19.0.1.0.0',
    'summary': 'Capacity And Demand Report Dashboardn',
    'author': 'The Lange Companies',
    'depends': ['base', 'mrp', 'sale', 'crm'],
    'data': [
        "security/ir.model.access.csv",
        'views/capacity_demand_client_action.xml',
        'views/holiday_data_views.xml',
    ],
'assets': {
        'web.assets_backend': [
           'capacity_and_demand_report/static/src/js/capacity_and_demand_dashboard.js',
           'capacity_and_demand_report/static/src/xml/capacity_and_demand_dashboard.xml',
           'capacity_and_demand_report/static/src/css/capacity_dashboard.css',
    ],
},
    'license': "LGPL-3",
    'installable': True,
    'application': False,
}
