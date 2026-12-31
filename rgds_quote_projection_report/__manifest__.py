{
    'name':'RGDS Quote & Project Report',
    'version':'19.0.1.0.0',
    'summary':"""RGDS Quote & Project Report Dashboard""",
    'description': """RGDS Quote & Project Report Dashboard""",
    'author': "The Lange Companies",
    'depends': ['base','crm','sale'],
    'installable': True,
    'auto_install': False,
    'data': [
        'views/rgds_quote_projection_report.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'rgds_quote_projection_report/static/src/js/rgds_quote_projection_dashboard.js',
            'rgds_quote_projection_report/static/src/xml/rgds_quote_projection_dashboard.xml',
            'https://fastly.jsdelivr.net/npm/echarts@5.5.1/dist/echarts.min.js',
        ]
    },

}