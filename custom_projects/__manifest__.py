# -*- coding: utf-8 -*-
{
    'name':'Custom Projects',
    'version':'19.0.1.0.0',
    'description': """ Custom Projects from CRM """,
    'author': 'The Lange Companies',
    'depends': ['base','crm'],
    'installable': True,
    'data': [
        'data/cp_sequence.xml',
        'data/task_stages_data.xml',
        'views/crm_lead.xml',
        'views/project_project.xml',
        'views/project_task_type.xml',
    ],
    "license": "LGPL-3",
    "application": False,

}
