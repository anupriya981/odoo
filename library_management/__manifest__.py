{
    'name': 'Library Management',
    'version': '20.0.1.0.0',
    'summary': 'Creating and Using Window Actions in Odoo 20',
    'category': 'Services/Library',
    'author': 'Cybrosys Techno Solutions',
    'license': 'LGPL-3',
    'depends': ['base'],
    'data': [
        'security/ir.access.csv',
        'views/library_book_views.xml',
        'views/library_menus.xml',
    ],
    'installable': True,
    'application': True,
}
