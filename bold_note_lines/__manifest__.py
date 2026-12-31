# -*- coding: utf-8 -*-
{
    'name': 'Bold Note Lines',
    'version': '19.0.1.0.0',
    'summary': "Changing the 'Add a Note' item into Bold from italic",
    'description': '''
            Changing the 'Add a Note' item into Bold from italic 
           ''',
    'author': "The Lange Companies",
    'depends': ['base','sale'],
    'data': [
        'views/bold_note_lines_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'bold_note_lines/static/src/components/**/*',
        ],
    },
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}