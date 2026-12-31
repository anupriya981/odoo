{
    'name': 'CRM Lead Probability Selection',
    'version': '18.0.1.0.0',
    'summary': 'Add a selection field for probability in CRM leads.',
    'description': 'This module adds a selection field to crm.lead to select from predefined probability values.',
    'author': 'The Lange Companies',
    'license': 'LGPL-3',
    'depends': ['crm'],
    'data': [
        'views/crm_lead_views.xml',
        'views/crm_lead_kanban_view.xml',
    ],
    'installable': True,
    'application': False,
}
