# -*- coding: utf-8 -*-
{
    'name': 'Reference Fields Demo',
    'version': '18.0.1.0.0',
    'category': 'Technical',
    'summary': 'Demonstrates Reference and Many2oneReference fields in Odoo 18',
    'description': """
        This module demonstrates the usage of Reference and Many2oneReference
        fields in Odoo 18. It includes a PersonalDetails model with examples
        of both field types to showcase their differences and use cases.
    """,
    'author': 'Cybrosys Techno Solutions',
    'depends': ['base', 'sale_management', 'purchase', 'stock'],
    'data': [
        'security/ir.model.access.csv',
        'views/personal_details_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
