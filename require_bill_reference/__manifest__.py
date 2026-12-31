# -*- coding: utf-8 -*-
{
    'name':'Require Bill Reference',
    'version':'19.0.1.0.0',
    'description': """ To require the Bill Reference field inside the Vendor Bill to be entered before it can be confirmed """,
    'author': 'The Lange Companies',
    'depends': ['base','account'],
    'installable': True,
    'data': [
        'views/account_move.xml',
    ],
    "license": "LGPL-3",
    "application": False,

}
