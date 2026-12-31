{
    'name': 'Acquipt Check Printing',
    'version': '19.0.1.0.0',
    "license": "LGPL-3",
    'summary': 'Acquipt check templates',
    'description': 'Check templates for the company Acquipt',
    'author': 'The Lange Companies',
    'depends': ['base','account_check_printing', 'l10n_us_check_printing'],
    'data': [
        'data/check_printing.xml',
        'report/print_blank_check_stock.xml',
        'report/print_check.xml',
        'views/account_account.xml',
    ],
    'installable': True,
    'application': False,

}
