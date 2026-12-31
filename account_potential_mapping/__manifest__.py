{
    'name': 'Account Potential Mapping',
    'version': '19.0.1.0.0',
    'category': 'Accounting',
    'author': "The Lange Companies",
    "license": "LGPL-3",
    'summary': 'Add Potential Mapping field to Chart of Accounts',
    'depends': ['base','mail','account'],
    'data': [
        'views/account_account_views.xml',
    ],
    'installable': True,
    'application': True,
}