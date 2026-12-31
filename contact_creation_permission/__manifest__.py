{
    'name': 'Contact Creation Permission',
    'version': '19.0.1.0.0',
    'summary': 'Adds a permission setting for creating company contacts.',
    'description': 'This module adds a new security group "Create Company Contacts". Users without this permission can only create individual contacts.',
    'author': "The Lange Companies",
    'depends': ['base'],
    'data': [
        'security/res_groups.xml',
        'views/res_partner_views.xml',
    ],
    'installable': True,
    'application': False,
}
