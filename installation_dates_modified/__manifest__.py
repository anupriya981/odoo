{
    'name': 'Installation Dates Modified',
    'version': '19.0.1.0.0',
    'summary': 'Notify Installation Coordinator when installation details are changed',
    'description': """
        Sends an Odoo inbox notification to Jessica Kelly (Installation Coordinator)
        when Installer, Est. Install Date, or Actual Install Date fields are modified
        on a Sales Order by any user other than herself.
    """,
    'author': 'The Lange Companies',
    'license': 'LGPL-3',
    'depends': ['sale_customisation', 'mail'],
    'data': [
        'security/ir.model.access.csv',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
