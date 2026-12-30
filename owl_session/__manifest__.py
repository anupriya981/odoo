# -*- coding: utf-8 -*-
{
    'name' : 'OWL Session',
    'version': '19.0.1.1.0',
    'description': """owl""",
    'category': '',
    'website': 'www.mycompanyewebsite.com',
    'license': "LGPL-3",
    'sequence': 1,
    'depends': ['web'],
    'data': [
        'data/parent_data.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'owl_session/static/src/js/parent_workshop.js',
            'owl_session/static/src/js/parent_extend_workshop.js',
            'owl_session/static/src/js/parent_hook.js',
            'owl_session/static/src/js/parent.js',
            'owl_session/static/src/js/child.js',

            'owl_session/static/src/xml/parent_template.xml',
            # 'owl_session/static/src/xml/extend_parent.xml',
            'owl_session/static/src/xml/parent_hook.xml',
            'owl_session/static/src/xml/parent_view.xml',
            'owl_session/static/src/xml/child.xml',
        ],
    },
    'application': True,
    'installable': True
}