{
    "name": "Restrict Sales Create Invoice Button",
    "depends": ["base", 'sale_management'],
    "category": "Contacts",
    "version": '19.0.1.0.0',
    'author': 'The Lange Companies',
    "data": [
        'views/sale_order_views.xml',
    ],
    "license": "LGPL-3",
    "summary": "Restrict Sales Create Invoice Button all users except 'sr staff accountant', 'sr staff accountant 2', 'staff accountant' and 'AR Clerk'",
    "application": False,
    "installable": True,
}
