# -*- coding: utf-8 -*-
{
    'name': 'Component Composition Demo',
    'version': '1.0',
    'category': 'Hidden',
    'summary': 'Demonstrate OWL component composition',
    'depends': ['base', 'web'],
    'data': [
        'views/menu.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'owl_component_composition/static/src/**/*',
        ],
    },
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
