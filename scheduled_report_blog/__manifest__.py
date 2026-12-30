# -*- coding: utf-8 -*-
{
    'name' : 'Scheduled Report',
    'version': '19.0.1.1.0',
    'description': """owl""",
    'website': 'www.mycompanyewebsite.com',
    'license': "LGPL-3",
    'sequence': 1,
    'depends': ['base', 'mail','sale'],
    'data': [
        'security/ir.model.access.csv',

        'views/student_performance_view.xml',
        'views/res_partner_view.xml',
        'views/model.xml',

        'reports/student_performance_report.xml',
        'reports/student_performance_action.xml',

        'data/ email_template.xml',
        'data/cron_job.xml',

    ],
    'application': True,
    'installable': True
}