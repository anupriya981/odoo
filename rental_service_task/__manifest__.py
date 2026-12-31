# -*- coding: utf-8 -*-
{
    'name': 'Rental Service Task Automation',
    'version': '19.0.1.0.0',
    'category': 'Services/Project',
    'author': 'The Lange Companies',
    'summary': 'Creates a Field Service task when a unit is assigned to a rental order.',
    'depends': [
        'sale_management', 
        'project', 
        'industry_fsm', 
        'industry_fsm_report', 
        'rental_customization', 
        'sage_customisations'
    ],
    'data': [
        'views/sale_order_views.xml',
    ],
    'installable': True,
    'license': 'LGPL-3',
}
