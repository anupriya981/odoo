# -*- coding: utf-8 -*-
{
    'name': 'Lyondell Template',
    "version": '19.0.1.0.0',
    'author': 'The Lange Companies',
    # 'depends': ['base', 'mail'],
    'depends': ['base','mail', 'account'],
    'data': [
        'views/account_move.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}