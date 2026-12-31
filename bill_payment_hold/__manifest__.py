{
    'name': 'Bill Payment Hold',
    'version': '19.0.1.0.0',
    'summary': 'module for hold the payments of bill',
    'description': 'Customisation for hold the functionality in of make payment in the bills',
    'author': "The Lange Companies",
    "license": "LGPL-3",
    'depends': ['base','account','invoice_dynamic_approval'],
    'data': [
        'views/account_move_views.xml',
    ],
}
