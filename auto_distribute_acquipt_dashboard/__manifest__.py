{
    'name': 'Auto Distribute Acquipt Dashboard',
    'version': '19.0.1.0.0',
    'license': 'LGPL-3',
    'author': 'The Lange Companies',
    'depends': ['base', 'mail','spreadsheet','spreadsheet_dashboard'],
    'data': [
        'data/ir_cron_data.xml',
        'data/mail_template.xml',
        'views/spreadsheet_dashboard_view_form.xml',
    ],
    # 'assets': {
    #     'spreadsheet.o_spreadsheet': [
    #         'auto_distribute_acquipt_dashboard/static/src/spreadsheet_report.js',
    #         ]
    # },
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}