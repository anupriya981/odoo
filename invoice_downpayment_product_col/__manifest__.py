{
    'name': 'Invoice Downpayment Product Column',
    'version': '19.0.1.0.0',
    'category': 'Accounting/Accounting',
    'author': "The Lange Companies",
    'summary': 'Adds a Product column to the invoice report to detail downpayments.',
    'description': """
        This module introduces a Product column to the invoice PDF report right next to the Description.
        This provides customers with clarity on what a downpayment corresponds to (e.g. Delivery, Installment)
        when Odoo generates \"50% down payment\" description lines.
    """,
    'depends': ['account', 'sale'],
    'data': [
        'views/report_invoice.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
