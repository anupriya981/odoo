# -*- coding: utf-8 -*-
{
    'name': 'Sage Customization',
    'version': '18.0.1.0.0',
    'author': 'The Lange Companies',
    'depends': [
        'base','product','stock',
    ],
    'data': [
        'views/res_partner_views.xml',
        'views/product_template_views.xml',
        'views/stock_warehouse_views.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
}
