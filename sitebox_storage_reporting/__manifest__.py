{
    'name': 'Sitebox Storage Reporting',
    'version': '19.0.1.0.0',
    'description': """ Dashboard for Sitebox Storage Reporting""",
    'license': 'LGPL-3',
    'author': "The Lange Companies",
    'depends': ['base', 'sale','sale_renting'],
    'installable': True,
    'auto_install': False,
    'data': [
        'security/ir.model.access.csv',
        'data/ir_cron_data.xml',
        'data/security.xml',
        'views/delivery_address_batch_views.xml',
        'views/res_partner_views.xml',
        'views/sbs_reporting_dashboard.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'sitebox_storage_reporting/static/src/js/sbs_reporting_dashboard.js',
            'sitebox_storage_reporting/static/src/xml/sbs_reporting_dashboard.xml',
            'sitebox_storage_reporting/static/src/js/sbs_market_penetration.js',
            'sitebox_storage_reporting/static/src/xml/sbs_customer_penetration.xml',
            'sitebox_storage_reporting/static/src/js/sbs_product_availability_dashboard.js',
            'sitebox_storage_reporting/static/src/xml/sbs_product_availabilty.xml',
            'sitebox_storage_reporting/static/src/js/sbs_collections_dashboard.js',
            'sitebox_storage_reporting/static/src/xml/sbs_collections_dashboard.xml',
            'https://fastly.jsdelivr.net/npm/echarts@5.5.1/dist/echarts.min.js',
        ]
    },

    }
