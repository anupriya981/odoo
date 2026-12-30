# -*- coding: utf-8 -*-
{
    'name': 'Custom Invoice Mail Template',
    'version': '19.0.1.0.0',
    'summary': 'Demonstrates how to inherit and update the Odoo invoice mail template',
    'description': """
        This module customizes the default Account Invoice email template
        (email_template_edi_invoice) to include the invoice date in the subject line.

        Blog Reference:
        "How to Inherit & Update an Existing Mail Template in Odoo 19"
    """,
    'category': 'Accounting',
    'author': 'Cybrosys Techno Solutions',
    'company': 'Cybrosys Techno Solutions',
    'maintainer': 'Cybrosys Techno Solutions',
    'website': 'https://www.cybrosys.com',
    'depends': ['account','purchase'],
    'data': [
        'data/mail_template_data.xml',
    ],
    'license': 'AGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}
