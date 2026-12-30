# -*- coding: utf-8 -*-
{
    'name' : 'Sale Update',
    'version': '19.0.1.1.0',
    'description': """Sales management""",
    'category': '',
    'website': 'www.mycompanyewebsite.com',
    'license': "LGPL-3",
    'sequence': 1,
    'depends': ['base', 'sale','education_core'],
    'data': [
        "views/sale_order_views.xml",
        "views/product_kit_view.xml",
    ],
    'application': False,
    'installable': True
}