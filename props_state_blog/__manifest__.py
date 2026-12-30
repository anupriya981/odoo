# -*- coding: utf-8 -*-
{
    'name' : 'props & state',
    'version': '19.0.1.1.0',
    'description': """owl""",
    'website': 'www.mycompanyewebsite.com',
    'license': "LGPL-3",
    'sequence': 1,
    'depends': ['web'],
    'data': [
        'views/menu.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'props_state_blog/static/src/js/productitem.js',
            'props_state_blog/static/src/xml/productitem.xml',

            'props_state_blog/static/src/js/productlist.js',
            'props_state_blog/static/src/xml/productlist.xml',
        ],
    },
    'application': True,
    'installable': True
}