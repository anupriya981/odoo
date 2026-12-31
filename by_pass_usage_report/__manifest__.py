{
    'name': 'By pass usage report',
    'version': '19.0.1.0.0',
    'author': "The Lange Companies",
    "license": "LGPL-3",
    'description': 'Report view for Vendor By-Pass usage',
    'depends': ['base', 'account'],
    'data': [
        'views/by_pass_usage_report_action.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'by_pass_usage_report/static/lib/flatpickr/flatpickr.min.js',
            'by_pass_usage_report/static/lib/flatpickr/flatpickr.min.css',
            'by_pass_usage_report/static/src/js/by_pass_usage_report.js',
            'by_pass_usage_report/static/src/xml/by_pass_usage_report.xml',
            'by_pass_usage_report/static/src/css/vendor_bypass_usage_report.css',
        ]
    }

}
