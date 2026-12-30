# -*- coding: utf-8 -*-
{
    'name': 'Multi Step Approval',
    'version': '19.0.1.0.0',
    'summary': 'Multi-Step Approval Workflow with Email Notifications in Odoo 19.',
    'description': """
        This module demonstrates how to add Email Notifications for 
        Multi-Step Approvals in a custom Odoo 19 module.
        It implements an automated multi-step approval workflow 
        (Draft → Manager Approval → Finance Approval → Approved/Rejected)
        with email notifications sent to each approver at every stage transition.
    """,
    'category': 'Operations/Approvals',
    'author': 'Cybrosys Technologies',
    'website': 'https://www.cybrosys.com',
    'license': 'LGPL-3',
    'depends': ['base', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'data/email_template.xml',
        'views/multi_step_approval_views.xml',
    ],
    'installable': True,
    'application': True,
}
