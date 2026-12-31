{
    'name': 'Sign Customisation',
    'version': '18.0.1.0.0',
    'summary': 'Add loan number and borrower to sign request views',
    'description': 'This module adds the loan number and borrower name to the kanban and list views for the sign module.',
    'author': "The Lange Companies",
    'license': 'LGPL-3',
    'depends': ['sign', 'dev_loan_management', 'sign_module_auto_fill_option'],
    'data': [
        'views/sign_request_views.xml',
    ],
    'installable': True,
    'application': False,
}
