# -*- coding: utf-8 -*-
{
    'name': 'Sequence Number Demo',
    'version': '19.0.1.0.0',
    'summary': 'Demonstrate how to create and use Sequence Numbers in Odoo 19.',
    'description': """
        This module demonstrates the creation and usage of ir.sequence in Odoo 19.
        It defines a custom model (custom.model) with an auto-generated sequence
        number assigned on record creation using ir.sequence.next_by_code().
    """,
    'category': 'Development Tools',
    'author': 'Cybrosys Technologies',
    'website': 'https://www.cybrosys.com',
    'license': 'LGPL-3',
    'depends': ['base', 'mail', 'product'],
    'data': [
        'security/ir.model.access.csv',
        # 'data/sequence_data.xml',
        'views/warranty_request.xml',
    ],
    'installable': True,
    'application': True,
}


