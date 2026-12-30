# -*- coding: utf-8 -*-
{
    'name': 'XML Data Files Demo',
    'version': '19.0.1.0.0',
    'summary': 'Demonstrate XML data files, noupdate, and Commands in Odoo 19.',
    'description': """
        This module demonstrates the use of XML data files for importing
        data into Odoo modules. It covers:
        - Basic record creation via XML
        - The noupdate="1" attribute
        - Command.link() for Many2many fields
        - Command.create() for One2many fields
    """,
    'category': 'Development Tools',
    'author': 'Cybrosys Technologies',
    'website': 'https://www.cybrosys.com',
    'license': 'LGPL-3',
    'depends': ['base', 'sales_team'],
    'data': [
        'security/ir.model.access.csv',
        'views/xml_data_demo_views.xml',
        'data/master_data.xml',
    ],
    'demo': [
        'demo/demo_data.xml',
    ],
    'installable': True,
    'application': True,
}
