# -*- coding: utf-8 -*-
{
    'name': 'Sale Order Line Task Status',
    'version': '19.0.1.0.0',
    'summary': 'Displays the linked task status on each sale order line.',
    'description': """
        Adds a "Task Status" column to the Sale Order Line list,
        positioned immediately to the right of the "Related Task" column.
        The status is automatically fetched from the project task linked
        to the sale order line via the task_id field.
    """,
    'category': 'Sales/Sales',
    'author': 'LANGE',
    'depends': [
        'sale',
        'project',
        'industry_fsm_sale',
    ],
    'data': [
        'views/sale_order_views.xml',
        'views/sale_order.xml',
    ],
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
