# -*- coding: utf-8 -*-
{
    'name': 'MRP Shop Floor Dark Mode Readability',
    'version': '1.0',
    'category': 'Manufacturing/Manufacturing',
    'summary': 'Enhanced dark mode style for Shop Floor',
    'description': """
        This module improves the readability of the Odoo Shop Floor (mrp_display) 
        when using the Dark Mode theme. 
        It specifically targets:
        - Work Center navigation buttons (top bar)
        - MO card text and borders
        - Badge contrast
    """,
    'depends': ['mrp_workorder', 'web'],
    'data': [],
    'assets': {
        'web.assets_backend': [
             'mrp_shop_floor_dark_mode/static/src/xml/mrp_display_templates.xml',
        ],
    },
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
