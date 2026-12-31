{
    'name': 'Task Warehouse',
    'version': '19.0.1.0.0',
    'summary': 'Add warehouse to project task from sale order line.',
    'description': 'This module adds a many2one field to store the warehouse by inheriting project.task and adds the field in the form view.',
    'author': "The Lange Companies",
    'license': 'LGPL-3',
    'depends': ['project', 'sale_project'],
    'data': [
        'views/project_task_views.xml',
    ],
    'installable': True,
    'application': False,
}
